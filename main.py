import csv  
import io   

from fastapi import FastAPI, File, HTTPException, UploadFile
from checks import find_problems

app = FastAPI(title="Colvia")

@app.get("/")
def home():
    return {"message": "Colvia backend is running"}

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):

    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Please upload a .csv file")

    # It arrives as bytes (computer language)
    # await means "wait until the reading is finished"
    raw = await file.read()

    # Turn the bytes into normal text
    # try means "attempt this". except means "if it fails, do this instead"
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="Please save the file as CSV UTF-8")

    # Understand the text as a table
    # DictReader takes the first line as the column names
    # So a row becomes {"full_nm": "Asha", "marks": "8.7"}
    reader = csv.DictReader(io.StringIO(text))

    # No column names at all means the file is empty
    if not reader.fieldnames:
        raise HTTPException(status_code=400, detail="This file is empty")

    # Put all the rows in a list, so we can count them
    rows = list(reader)

    return {
        "columns": reader.fieldnames,  # the column names
        "problems": find_problems(reader.fieldnames, rows),  # anything fishy we found
        "total_rows": len(rows),       # len means "how many"
        "rows": rows[:5],              # [:5] means "only the first 5"
    }