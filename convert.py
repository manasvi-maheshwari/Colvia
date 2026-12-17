# This file has one job: convert marks to one scale (out of 10),
# but only when a human approves

import json
import sqlite3

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from database import DB_FILE

router = APIRouter()


# What the user tells us
class ConvertRequest(BaseModel):
    column: str                     # which column has the marks, like "score"
    group_by: str                   # which column decides the scale, like "college"
    scales: dict[str, float]        # what each group marks out of, like {"VIT": 10}
    grades: dict[str, float] = {}   # optional: what letters are worth, like {"A+": 10}


def run_sql(sql, values=()):
    connection = sqlite3.connect(DB_FILE)
    try:
        # Conversions get their own table, so the original upload is never touched
        connection.execute(
            "CREATE TABLE IF NOT EXISTS conversions (upload_id INTEGER PRIMARY KEY, data TEXT)"
        )
        result = connection.execute(sql, values).fetchall()
        connection.commit()
        return result
    finally:
        connection.close()  # finally = close it even if something went wrong


# Converts ONE student. Gives back two things: (the answer, the problem)
def convert_one(row, request):
    text = (row.get(request.column) or "").strip()
    group = (row.get(request.group_by) or "").strip()

    # Case 1: it's a letter grade we were told about
    if text in request.grades:
        return request.grades[text], None

    # Case 2: it should be a number
    try:
        value = float(text.rstrip("%"))
    except ValueError:
        return None, f"can't read '{text}'"

    if group not in request.scales:
        return None, f"no scale given for '{group}'"

    scale = request.scales[group]
    if not 0 <= value <= scale:
        return None, f"{value:g} can't be out of {scale:g}"

    return round(value / scale * 10, 2), None


# Converts the WHOLE file, one student at a time
def convert_all(upload_id, request):
    found = run_sql("SELECT data FROM uploads WHERE id = ?", (upload_id,))
    if not found:
        raise HTTPException(404, "No upload with this id")

    rows = json.loads(found[0][0])
    if not rows:
        raise HTTPException(400, "This file has no students in it")

    for name in [request.column, request.group_by]:
        if name not in rows[0]:
            raise HTTPException(400, f"This file has no column called '{name}'")

    for group, scale in request.scales.items():
        if scale <= 0:
            raise HTTPException(400, f"The scale for '{group}' must be more than 0")

    for grade, worth in request.grades.items():
        if not 0 <= worth <= 10:
            raise HTTPException(400, f"The grade '{grade}' must be worth between 0 and 10")

    needs_review = []
    for number, row in enumerate(rows, start=1):
        answer, problem = convert_one(row, request)
        # A bad row gets an empty answer and goes on the review list.
        # It does NOT stop the other students from being converted
        row[request.column + "_out_of_10"] = answer
        if problem:
            needs_review.append({"row": number, "problem": problem})

    return rows, needs_review


def summary(rows, needs_review, saved):
    return {
        "saved": saved,
        "total_rows": len(rows),
        "converted": len(rows) - len(needs_review),
        "needs_review_count": len(needs_review),
        "needs_review": needs_review[:20],
        "first_10_rows": rows[:10],
    }


@router.post("/uploads/{upload_id}/preview")
def preview(upload_id: int, request: ConvertRequest):
    rows, needs_review = convert_all(upload_id, request)
    return summary(rows, needs_review, saved=False)


@router.post("/uploads/{upload_id}/approve")
def approve(upload_id: int, request: ConvertRequest):
    rows, needs_review = convert_all(upload_id, request)
    run_sql(
        "INSERT OR REPLACE INTO conversions (upload_id, data) VALUES (?, ?)",
        (upload_id, json.dumps(rows)),
    )
    return summary(rows, needs_review, saved=True)


@router.post("/uploads/{upload_id}/undo")
def undo(upload_id: int):
    found = run_sql(
        "DELETE FROM conversions WHERE upload_id = ? RETURNING upload_id", (upload_id,)
    )
    if not found:
        raise HTTPException(404, "There is nothing to undo")
    return {"message": "Undone. Your original data is exactly as it was"}