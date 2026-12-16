from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def home():
    return {"message": "Inventory API is running"}
