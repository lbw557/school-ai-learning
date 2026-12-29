from fastapi import FastAPI
app = FastAPI()

tasks = {
    1: {
        "id": 1,
        "name": "学习 FastAPI",
        "status": "waiting"
    }
}


@app.get("/task")
def show():
    return 	{"action": "query"}

@app.post("/task")
def post_task():
    return  {"action": "create"}

@app.put("/task")
def put_task():
    return {"action": "update"}

@app.delete("/task")
def delete_task():
    return {"action": "delete"}

@app.get("/tasks")
def get_tasks():
    lists=[]
    for task in tasks:
        lists.append(tasks[task])
    return lists

@app.post("/tasks")
def post_tasks():
    if tasks.get(2):
        return {"message": "任务已存在"}
    else:
        tasks[2]={
        "id": 2,
        "name": "学习 HTTP 方法",
        "status": "waiting"
        }
        return {
            "id": 2,
            "name": "学习 HTTP 方法",
            "status": "waiting"
            }

@app.put("/tasks/2")
def put_tasks():
    if not tasks.get(2):
        return {"message": "任务不存在"}
    else:
        tasks[2]={
    "id": 2,
    "name": "学习 HTTP 方法",
    "status": "finished"
            }
        return {
    "id": 2,
    "name": "学习 HTTP 方法",
    "status": "finished"
        }

@app.delete("/tasks/2")
def delete_tasks():
    if not tasks.get(2):
        return {"message": "任务不存在"}
    else:
        del tasks[2]
        return {"message": "删除成功"}