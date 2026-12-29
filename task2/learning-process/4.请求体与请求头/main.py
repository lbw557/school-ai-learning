from fastapi import FastAPI, Body, Header, Request

app = FastAPI()

tasks = {}

@app.post("/tasks")
def post(data:dict=Body(...)):
    tasks[data["id"]] = data
    return data
@app.get("/tasks")
def get():
    return tasks
@app.post("/messages")
def post2(content:str=Body(...),
          priority:int=Body(1),
          enabled:bool=Body(True),):
    return {"content":content,"priority":priority,"enabled":enabled}
@app.get("/client-info")
def get_client(user_agent:str|None=Header(None),
               x_request_id:str=Header(...),
               x_client_version:str=Header("1.0")):
    return {"user_agent":user_agent,"x_request_id":x_request_id,"x_client_version":x_client_version}
@app.post("/inspect")
async def inspect_request(request: Request):
    method=request.method
    path=request.url.path
    query=request.query_params
    content_type=request.headers["content-type"]
    request_id=request.headers["x-request-id"]
    body=await request.json()
    return {"method":method,"path":path,"query":query,"content_type":content_type,"request_id":request_id,"body":body}