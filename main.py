# ---------- TOOLS WE NEED ----------
import csv  # knows how to read CSV files (tables written as text)
import io   # lets Python treat some text as if it were a file

# FastAPI = builds the backend
# UploadFile, File = let us receive a file
# HTTPException = lets us send back an error message
from fastapi import FastAPI, File, HTTPException, UploadFile


# ---------- CREATE THE BACKEND ----------
app = FastAPI(title="Colvia")


# ---------- HOME PAGE ----------
# "get" means someone is ASKING us for something
@app.get("/")
def home():
    return {"message": "Colvia backend is running"}


# ---------- FILE UPLOAD ----------
# "post" means someone is SENDING us something
# So a file sent to /upload comes to this function
@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):

    # STEP 1: Is it a CSV?
    # lower() makes DATA.CSV into data.csv, so capital letters don't matter
    if not file.filename.lower().endswith(".csv"):
        # 400 means "there's a problem with what you sent"
        raise HTTPException(status_code=400, detail="Please upload a .csv file")

    # STEP 2: Read the file
    # It arrives as bytes (computer language)
    # await means "wait until the reading is finished"
    raw = await file.read()

    # STEP 3: Turn the bytes into normal text
    # try means "attempt this". except means "if it fails, do this instead"
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="Please save the file as CSV UTF-8")

    # STEP 4: Understand the text as a table
    # DictReader takes the first line as the column names
    # So a row becomes {"full_nm": "Asha", "marks": "8.7"}
    reader = csv.DictReader(io.StringIO(text))

    # No column names at all means the file is empty
    if not reader.fieldnames:
        raise HTTPException(status_code=400, detail="This file is empty")

    # Put all the rows in a list, so we can count them
    rows = list(reader)

    # STEP 5: Reply with what we found
    return {
        "columns": reader.fieldnames,  # the column names
        "total_rows": len(rows),       # len means "how many"
        "rows": rows[:5],              # [:5] means "only the first 5"
    }