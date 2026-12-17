from fastapi import FastAPI

app = FastAPI(title="Colvia")

@app.get("/")
def home():
    return {"message": "Colvia backend is running"}