from fastapi import FastAPI,Response,Header,Request
from fastapi.responses import JSONResponse
app = FastAPI()
@app.get("/health")
def health():
    return {"status": "ok"}
@app.post("/messages")
def messages(response: Response):
    response.status_code =201
    return {"status": "ok"}
@app.delete("/messages/1")
def delete_messages(response: Response):
    response.status_code =204
    return
@app.get("/client-info")
def client_info(response: Response,
                x_request_id:str=Header("unknown")):
    response.headers["X-Client-ID"] = x_request_id
    response.headers["x-service-version"]="1.0"
    return {"message":"success","request_id":x_request_id}
@app.get("/normal-json")
def normal_json():
    return {"message":"hello"}
@app.get("/normal-string")
def normal_string():
    return "hello"
@app.get("/plain-text")
def plain_text():
    return Response(content="hello",
    media_type="text/plain")
@app.get("/custom-json")
def custom_json():
    return JSONResponse(content={"message":"hello"},
                        headers={"X-Source":"custom"},
                        status_code=202)


d_task=FastAPI()
tasks = {
    1: {"name": "Python", "enabled": True},
    2: {"name": "FastAPI", "enabled": False}
}
@d_task.get("/tasks")
def tasks_show(response: Response):
    return JSONResponse(content=tasks,headers={"X-Total-Count":str(len(tasks))})
@d_task.get("/tasks/{task_id}")
def task(task_id: int):
    if task_id in tasks:
        return tasks[task_id]
    else:
        return JSONResponse(content={"message":"task not found"},
                            status_code=404)
@d_task.post("/tasks/{task_id}")
async def tasks_post(request: Request,
               task_id:int,response: Response):
    if task_id in tasks:
        response.status_code =409
        return {"message":"task already exists"}
    else:
        data=await request.json()
        tasks[task_id] = data
        return JSONResponse(content=data,
                            headers={"Location":f"/tasks/{task_id}"},
                            status_code=201)
@d_task.put("/tasks/{task_id}")
async def tasks_put(request: Request,task_id:int,response: Response):
    if not task_id in tasks:
        response.status_code =404
        return {"message":"task not found"}
    else:
        data=await request.json()
        tasks[task_id] = data
        return JSONResponse(content=data)
@d_task.delete("/tasks/{task_id}")
async def tasks_delete(task_id:int,response: Response):
    if not task_id in tasks:
        response.status_code =404
        return {"message":"task not found"}
    else:
        del tasks[task_id]
        response.status_code =204
        return