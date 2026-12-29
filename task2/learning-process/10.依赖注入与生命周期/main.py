from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, Request, Query, Header
from pydantic import BaseModel, Field


class Task(BaseModel):
    id: int
    title: str = Field(min_length=1, max_length=100)
    completed: bool = False


initial_tasks = {
    1: Task(id=1, title="Learn FastAPI"),
    2: Task(id=2, title="Learn Pydantic", completed=True),
    3: Task(id=3, title="Learn SQLite"),
    4: Task(id=4, title="Learn Docker", completed=True),
    5: Task(id=5, title="Learn Chroma")
}

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("[Startup] 初始化任务存储")
    app.state.tasks=initial_tasks.copy()
    yield
    print("[Shutdown] 清理任务存储")
    app.state.tasks.clear()
def get_pagination(offset:int=Query(default=0,ge=0),limit:int=Query(default=10,ge=1,le=100)):
    return {"offset":offset,"limit":limit}
def get_task_store(request: Request):
    return request.app.state.tasks
def get_db(tasks:dict=Depends(get_task_store)):
    print("[DB]Open connection")
    db={"connected":True,"tasks":tasks}
    try:
        yield db
    finally:
        print("[DB]Close connection")
        db["connected"]=False
def get_request_id(x_request_id:str=Header(default="unknown")):
    return x_request_id
def get_context(request_id=Depends(get_request_id),db=Depends(get_db)):
    return {"request_id":request_id,"db":db}
app = FastAPI(lifespan=lifespan)

@app.get("/tasks",response_model=list[Task])
def get_tasks(db=Depends(get_db),pagination=Depends(get_pagination)):
    temp=[]
    for task in db["tasks"].values():
        temp.append(task)
    temp=temp[pagination["offset"]:pagination["offset"]+pagination["limit"]]
    return temp
@app.get("/tasks/completed",response_model=list[Task])
def get_completed_tasks(db=Depends(get_db),pagination:dict=Depends(get_pagination)):
    temp=[]
    for task in db["tasks"].values():
        temp.append(task)
    completed_tasks=[]
    for task in temp:
        if task.completed:
            completed_tasks.append(task)
    completed_tasks = completed_tasks[pagination["offset"]:pagination["offset"]+pagination["limit"]]
    return completed_tasks
@app.get("/health")
def health(db=Depends(get_db)):
    return {"status":"ok","task_count":len(db["tasks"])}
@app.get("/db-test")
def test_db(a=Depends(get_db),b=Depends(get_db)):
    return {"connected":a["connected"],"same":a is b}
@app.get("/context")
def context(db=Depends(get_db),context=Depends(get_context)):
    return {"request_id":context["request_id"],"service":"task-service","connected":context["db"]["connected"],"task_count":len(db["tasks"])}
