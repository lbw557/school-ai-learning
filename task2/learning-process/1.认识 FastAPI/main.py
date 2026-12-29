from fastapi import FastAPI

app=FastAPI()
@app.get("/")
def nothing():
    return {"message": "Welcome to Task Manager"}

@app.get("/health")
def health():
    return {
    "status": "running"
}

@app.get("/info")
def info():
    return {
    "name": "Task Manager",
    "version": "1.0.0",
    "description": "A task management service"
}

