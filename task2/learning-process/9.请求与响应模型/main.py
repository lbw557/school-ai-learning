from fastapi.responses import JSONResponse
from pydantic import BaseModel,Field,ValidationError
from fastapi import FastAPI,Response
app = FastAPI()
class UserCreate(BaseModel):
    username: str=Field(max_length=20,min_length=3)
    password: str=Field(max_length=30,min_length=6)
    age:int=Field(ge=18,le=100)
    description:str|None=None

class UserInternal(BaseModel):
    username: str
    password: str
    id :int
    age:int
    description:str|None=None
    role:str="user"
    enabled:bool=True

class UserResponse(BaseModel):
    id :int
    username:str
    age:int
    description:str|None=None
    role:str
    enabled:bool
users = {}
next_id = 1
@app.post("/users",response_model=UserResponse)
def create_user(response_m:UserCreate,response:Response):
    try:
        global next_id
        users[next_id]=UserInternal(id=next_id,**response_m.model_dump())
        next_id+=1
        response.status_code=201
        return users[next_id-1]
    except ValidationError as err:
        return JSONResponse(content={"message":err.messages},status_code=404)
@app.get("/users",response_model=list[UserResponse])
def read_users(response:Response):
    temp=[]
    for user in users.values():
        temp.append(user)
    response.status_code=200
    return temp
@app.get("/users/{user_id}",response_model=UserResponse)
def read_user(user_id:int,response:Response):
    if user_id not in users:
        return JSONResponse(content={"message":"user not found"},status_code=404)
    return users[user_id]

test_user = {
    "id": 100,
    "username": "Alice",
    "password": "abcdef123",
    "age": "25",
    "description": None,
    "role": "user",
    "enabled": True,
    "internal_note": "test"
}

@app.get("/experiment/raw")
def experiment_raw():
    return test_user
@app.get("/experiment/filtered",response_model=UserResponse)
def experiment_filtered():
    return test_user
@app.get("/experiment/exclude-none",response_model=UserResponse,response_model_exclude_none=True)
def experiment_exclude_none():
    return test_user
@app.get("/experiment/json-response",response_model=UserResponse)
def experiment_json():
    return JSONResponse(content=test_user)
@app.get("/experiment/invalid-response",response_model=UserResponse)
def experiment_invalid():
    return {
    "id": 1,
    "username": "Tom",
    "age": "abc",
    "role": "user",
    "enabled": True
}
