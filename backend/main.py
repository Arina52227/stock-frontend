from fastapi import FastAPI

app = FastAPI(title="Stock ML API")


@app.get("/")
def root():
    return {"message": "Backend is running"}