from pydantic import BaseModel, Field, field_validator, ValidationError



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
