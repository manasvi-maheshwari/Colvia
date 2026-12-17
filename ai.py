import json  # converts between Python data and JSON text
import os    # lets us read our secret key

from dotenv import load_dotenv
from google import genai

load_dotenv()  # read the .env file

# Our phone line to Gemini
client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY"),
    http_options={"api_version": "v1beta", "timeout": 60000},
)

# The ONLY answers the AI is allowed to give
FIELDS = ["Name", "Email", "Marks", "Phone", "Unknown"]


def suggest_columns(columns):
    prompt = f"""
    These are column names from a student spreadsheet: {json.dumps(columns)}
    Match each column name to exactly one of these fields: {json.dumps(FIELDS)}
    If you are not sure, use "Unknown".
    Reply with a JSON object. Keys are the column names, values are the fields.
    """

    try:
        response = client.models.generate_content(
            model="gemini-flash-lite-latest",
            contents=prompt,
            # Ask for JSON, because code can read JSON easily
            config={"response_mime_type": "application/json"},
        )
        # Turn the AI's JSON text into a Python dictionary
        answer = json.loads(response.text)
        if not isinstance(answer, dict):
            raise ValueError("AI did not return an object")
    except Exception as error:
        # If the AI is slow, down or replies with nonsense, our app must not crash
        print("AI matching failed:", error)
        answer = {}

    # Never blindly trust an AI. Check every answer against our list
    matches = {}
    for column in columns:
        field = answer.get(column)
        matches[column] = field if field in FIELDS else "Unknown"
    return matches