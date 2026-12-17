import json     
import sqlite3  

DB_FILE = "colvia.db"

def create_table():
    # connect = open the database, like opening an Excel file
    connection = sqlite3.connect(DB_FILE)

    # id = a number for each upload (1, 2, 3...), given automatically
    connection.execute("""
        CREATE TABLE IF NOT EXISTS uploads (
            id INTEGER PRIMARY KEY,
            file_name TEXT,
            data TEXT
        )
    """)

    connection.commit()  # commit = save the change
    connection.close()   # close = we're done, shut the database

def save_upload(file_name, rows):
    connection = sqlite3.connect(DB_FILE)

    # The ? marks are blanks, filled by the two values on the last line
    # Using ? protects us from an attack called SQL injection
    cursor = connection.execute(
        "INSERT INTO uploads (file_name, data) VALUES (?, ?)",
        (file_name, json.dumps(rows)),
    )

    connection.commit()
    new_id = cursor.lastrowid  # the id this upload just got
    connection.close()
    return new_id

def get_uploads():
    connection = sqlite3.connect(DB_FILE)

    saved = connection.execute("SELECT id, file_name FROM uploads").fetchall()
    connection.close()

    return [{"id": row[0], "file_name": row[1]} for row in saved]