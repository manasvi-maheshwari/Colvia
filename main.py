# This is the front door of Colvia. It receives requests and calls our other files

import csv
import io

from fastapi import FastAPI, File, HTTPException, UploadFile

from ai import suggest_columns
from checks import find_problems
from convert import router as convert_router
from database import create_table, get_uploads, save_upload

app = FastAPI(title="Colvia")
app.include_router(convert_router)  # preview, approve and undo

create_table()


@app.get("/")
def home():
    return {"message": "Colvia backend is running"}


@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    # 1. Only accept CSV files
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Please upload a .csv file")

    # 2. Read the file and turn it into text
    raw = await file.read()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="Please save the file as CSV UTF-8")

    # 3. Turn the text into columns and rows
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        raise HTTPException(status_code=400, detail="This file is empty")
    rows = list(reader)

    # 4. Save it
    upload_id = save_upload(file.filename, rows)

    # 5. Ask the AI first, because the checker uses its answer
    suggestions = suggest_columns(reader.fieldnames)
    problems = find_problems(reader.fieldnames, rows, suggestions)

    # 6. Reply
    return {
        "id": upload_id,
        "columns": reader.fieldnames,
        "suggestions": suggestions,
        "problems": problems,
        "total_rows": len(rows),
        "rows": rows[:5],
    }


@app.get("/uploads")
def list_uploads():
    return get_uploads()