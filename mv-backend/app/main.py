from fastapi import FastAPI

app = FastAPI(title="MiniVault App")

@app.get("/")
def read_root():
    return {"message": "Welcome to MiniVault App", "status": 1}