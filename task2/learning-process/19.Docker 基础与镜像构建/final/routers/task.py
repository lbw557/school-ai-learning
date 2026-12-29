from fastapi import FastAPI, Depends, Request, Query, Header, Response, APIRouter
from schemas.task import TaskCreate,TaskUpdate,TaskResponse
from services.task import service_create_task,service_read_task,service_list_tasks,service_update_task,service_delete_task
from database import get_db
from starlette.responses import JSONResponse
def get_pagination(offset:int=Query(default=0,ge=0),limit:int=Query(default=10,ge=1,le=100)):
    return {"offset":offset,"limit":limit}

router = APIRouter()
@router.post("/tasks",response_model=TaskResponse)
def create_task(response:Response,request:Request,task:TaskCreate,db=Depends(get_db)):
    result=service_create_task(task, db, request)
    if result:
        response.status_code=201
        return dict(result)
    else:
        response.status_code=404
        raise
@router.get("/tasks/{task_id}",response_model=TaskResponse)
def read_task(task_id:int,db=Depends(get_db)):
    result=service_read_task(task_id, db)
    if result:
        return dict(result)
    else:
        return JSONResponse(status_code=404,content={"detail":"Task not found"})
@router.get("/tasks",response_model=list[TaskResponse])
def list_tasks(db=Depends(get_db),status:str|None=Query(default=None,pattern="^(pending|running|completed)$"),pagination:dict=Depends(get_pagination)):
    result=service_list_tasks(db, status, pagination)
    return result
@router.patch("/tasks/{task_id}",response_model=TaskResponse)
def update_task(request:Request,task_id:int,task:TaskUpdate,db=Depends(get_db)):
    result=service_update_task(task_id, task, db, request)
    if result:
        return result
    else:
        return JSONResponse(
            status_code=404,
            content={"detail": "Task not found"}
        )
@router.delete("/tasks/{task_id}")
def delete_task(request:Request,response:Response,task_id:int,db=Depends(get_db)):
    result=service_delete_task(task_id,db,request)
    if result:
        response.status_code=204
    else:
        response.status_code=404