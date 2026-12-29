from fastapi import FastAPI,Query

app = FastAPI()

tasks = {
    1: {"name": "学习 Python", "status": "finished"},
    2: {"name": "学习 FastAPI", "status": "running"},
    3: {"name": "学习 SQLite", "status": "waiting"},
    4: {"name": "学习 Docker", "status": "waiting"},
    5: {"name": "学习 HTTP", "status": "finished"}
}

@app.get("/task/{task_id}")
def read_task(task_id: int):
    if tasks.get(task_id):
        return tasks.get(task_id)
    else:
        return {"message": "Task not found"}

@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    if tasks.get(task_id):
        tasks.pop(task_id)
        return {"message": "Task deleted"}
    else:
        return {"message": "Task not found"}

@app.get("/tasks")
def read_tasks(status:str=Query(None),
               keyword:str=Query(None),
               offset:int=Query(0),
               limit:int=Query(10)):
        rest=tasks.copy()
        if status is not None:
            for key,task in tasks.items():
                if not task["status"] == status:
                    rest.pop(key)
        if keyword:
            for key,task in tasks.items():
                if not keyword in task["name"]:
                    if key in rest.keys():
                        rest.pop(key)
        if rest:
            for i in range(offset):
                if not rest:
                    break
                rest.pop(next(iter(rest.keys())))
            final={}
            it=iter(rest.items())
            for i in range(limit):
                try:
                    k,v = next(it)
                    final[k]=v
                except StopIteration:
                    break
            return final
        return rest

@app.post("/tasks")
def create_task(task_id:int,
                name:str,
                status:str=Query("waiting")):
    add=dict(name=name,status=status)
    tasks[task_id]=add

@app.put("/tasks/{task_id}")
def update_task(task_id:int,
                name:str,
                status:str):
    if tasks.get(task_id):
        update_data=dict(name=name,status=status)
        tasks[task_id]=update_data