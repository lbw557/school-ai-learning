import asyncio
import json
import time
from repositories.task import get_tasks_by_id
from exceptions import TaskNotFound
def check_id(task_id,db):
    task = get_tasks_by_id(task_id,db)
    if task:
        return True
    else:
        raise TaskNotFound("Task not found")
def sync_stream():
    for i in range(1,6):
        time.sleep(1)#每一秒输出一个
        yield f"Progress:{i*20}%\n"
async def async_stream(count:int,interval:float):
    for i in range(1,count+1):
        await asyncio.sleep(interval)#每interval输出一个
        yield f"Progress:{i*(100/count)}%\n"
async def stream_tasks(task_id,db):
    task = get_tasks_by_id(task_id, db)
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
        yield f"event:progress\ndata:{i*20}\n\n"#\n截断，\n\n终止
    await asyncio.sleep(1)
    yield "event:completed\ndata:100\n\n"
async def get_tasks_sse(request,task_id,db):
    task = get_tasks_by_id(task_id, db)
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