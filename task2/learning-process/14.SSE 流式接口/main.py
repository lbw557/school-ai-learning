#并不是 StreamingResponse 无法在生成器内部判断任务是否存在，而是判断时机可能已经太晚，无法修改已经发送的 HTTP 状态码。
#SSE 使用特定的 HTTP 响应类型：Content-Type: text/event-stream
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, Request, Query, Header,Response
from pydantic import BaseModel, Field, field_validator, ValidationError
from starlette.responses import JSONResponse
from fastapi.responses import StreamingResponse
import asyncio
import json
from database import init_db,get_db

@asynccontextmanager
async def lifespan(app:FastAPI):
    init_db()
    yield

class TaskCreate(BaseModel):
    title:str=Field(min_length=1,max_length=100)
    description:str|None=Field(default=None)
    priority:int=Field(default=1,ge=1,le=5)
class TaskUpdate(BaseModel):
    status:str=Field(...)
    @field_validator('status')
    def status_validator(cls, v):
        if v != "pending" and v != "running" and v != "completed":
            raise ValueError("非法任务状态")
        return v

class TaskResponse(BaseModel):
    id:int
    title:str
    description:str|None
    priority:int
    status:str
def get_pagination(offset:int=Query(default=0,ge=0),limit:int=Query(default=10,ge=1,le=100)):
    return {"offset":offset,"limit":limit}
def sync_stream():
    for i in range(1,6):
        time.sleep(1)
        yield f"Progress:{i*20}%\n"
async def async_stream(count:int,interval:float):
    for i in range(1,count+1):
        await asyncio.sleep(interval)
        yield f"Progress:{i*(100/count)}%\n"
async def stream_tasks(task):
    for i in range(1,6):
        await asyncio.sleep(1)
        if i!=5:
            temp={}
            temp["task_id"]=task["id"]
            temp["title"]=task["title"]
            temp["progress"]=i*20
            temp["status"]="running"
            yield json.dumps(temp)+"\n"
        else:
            temp={}
            temp["task_id"]=task["id"]
            temp["title"]=task["title"]
            temp["progress"]=i*20
            temp["status"]="completed"
            yield json.dumps(temp)+"\n"
async def sse():
    for i in range(1,5):
        await asyncio.sleep(1)
        yield f"event:progress\ndata:{i*20}\n\n"
    await asyncio.sleep(1)
    yield "event:completed\ndata:100\n\n"
async def get_tasks_sse(request:Request,task):
    try:
        print(f"Stream opened: {task["id"]}")
        for i in range(1,6):
            await asyncio.sleep(1)
            if await request.is_disconnected():
                break
            if i!=5:
                temp={}
                temp["task_id"]=task["id"]
                temp["title"]=task["title"]
                temp["progress"]=i*20
                temp["status"]="running"
                yield "event:progress\ndata:"+json.dumps(temp)+"\n\n"
            else:
                temp={}
                temp["task_id"]=task["id"]
                temp["title"]=task["title"]
                temp["progress"]=i*20
                temp["status"]="completed"
                yield "event:completed\ndata:"+json.dumps(temp)+"\n\n"
    finally:
        print(f"Stream closed: {task["id"]}")

app = FastAPI(lifespan=lifespan)
@app.post("/tasks",response_model=TaskResponse)
def create_task(response:Response,task:TaskCreate,db=Depends(get_db)):
    conn, cursor =db
    try:
        cursor.execute("INSERT INTO tasks(title,description,priority) VALUES (?,?,?)",(task.title,task.description,task.priority))
        row_id = cursor.lastrowid
        cursor.execute("SELECT * FROM tasks WHERE id = ?",(row_id,))
        result = cursor.fetchone()
        conn.commit()
        response.status_code=201
        return {"id":cursor.lastrowid,"title":task.title,"description":task.description,"priority":task.priority,"status":result["status"]}
    except:
        conn.rollback()
        response.status_code=404
        raise
@app.get("/tasks/{task_id}",response_model=TaskResponse)
def read_task(task_id:int,db=Depends(get_db)):
    conn, cursor =db
    cursor.execute("SELECT * FROM tasks WHERE id = ?",(task_id,))
    result = cursor.fetchone()
    if result:
        return dict(result)
    else:
        conn.rollback()
        return JSONResponse(status_code=404,content={"detail":"Task not found"})
@app.get("/tasks",response_model=list[TaskResponse])
def list_tasks(db=Depends(get_db),status:str|None=Query(default=None,pattern="^(pending|running|completed)$"),pagination:dict=Depends(get_pagination)):
    conn, cursor =db
    offset = pagination["offset"]
    limit = pagination["limit"]
    if status:
        cursor.execute("SELECT * FROM tasks WHERE status = ? ORDER BY id LIMIT ? OFFSET ?",(status,limit,offset))
    else:
        cursor.execute("SELECT * FROM tasks ORDER BY id LIMIT ? OFFSET ?",(limit,offset))
    temp = cursor.fetchall()
    result = []
    for i in temp:
        result.append(dict(i))
    return result
@app.patch("/tasks/{task_id}",response_model=TaskResponse)
def update_task(task_id:int,task:TaskUpdate,db=Depends(get_db)):
    conn,cursor=db
    try:
        cursor.execute("UPDATE tasks SET status = ? WHERE id = ?",(task.status,task_id))
        count = cursor.rowcount
        cursor.execute("SELECT * FROM tasks WHERE id = ?",(task_id,))
        result = cursor.fetchone()
        if count!=0:
            conn.commit()
            return dict(result)
        else:
            conn.rollback()
            return JSONResponse(
                status_code=404,
                content={"detail": "Task not found"}
            )
    except:
        conn.rollback()
        raise
@app.delete("/tasks/{task_id}")
def delete_task(response:Response,task_id:int,db=Depends(get_db)):
    conn, cursor =db
    try:
        cursor.execute("DELETE FROM tasks WHERE id = ?",(task_id,))
        if cursor.rowcount!=0:
            conn.commit()
            response.status_code=204
        else:
            conn.rollback()
            response.status_code=404
    except Exception:
        conn.rollback()
        raise
@app.get("/stream/sync")
def sync():
    return StreamingResponse(sync_stream(),media_type="text/plain")
@app.get("/stream/async")
async def async_(count:int=Query(default=5,ge=1,le=20),interval:float=Query(default=1.0,ge=0.1,le=5.0)):
    return StreamingResponse(async_stream(count=count,interval=interval),media_type="text/plain")
@app.get("/tasks/{task_id}/progress")
def stream_read_task(response:Response,task_id:int,db=Depends(get_db),):
    conn,cursor =db
    cursor.execute("SELECT * FROM tasks WHERE id = ?",(task_id,))
    result = cursor.fetchone()
    if result:
        return StreamingResponse(stream_tasks(result),media_type="application/x-ndjson")
    else:
        response.status_code=404
        return None
@app.get("/sse")
def get_sse():
    return StreamingResponse(sse(),media_type="text/event-stream")
@app.get("/tasks/{task_id}/sse")
def sse_task(request:Request,response:Response,task_id:int,db=Depends(get_db)):
    conn,cursor =db
    cursor.execute("SELECT * FROM tasks WHERE id = ?",(task_id,))
    result = cursor.fetchone()
    if result:
        return StreamingResponse(get_tasks_sse(request,result),media_type="text/event-stream")
    else:
        response.status_code=404
        return None