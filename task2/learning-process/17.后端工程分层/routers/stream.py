from fastapi import FastAPI, Depends, Request, Query, Header,Response,APIRouter
from services.stream import sync_stream,async_stream,stream_tasks,sse,get_tasks_sse,check_id
from fastapi.responses import StreamingResponse
from database import get_db
router = APIRouter()
@router.get("/stream/sync")
def sync():
    return StreamingResponse(sync_stream(),media_type="text/plain")
@router.get("/stream/async")
async def async_(count:int=Query(default=5,ge=1,le=20),interval:float=Query(default=1.0,ge=0.1,le=5.0)):
    return StreamingResponse(async_stream(count=count,interval=interval),media_type="text/plain")
@router.get("/tasks/{task_id}/progress")
def stream_read_task(response:Response,task_id:int,db=Depends(get_db)):
    result = check_id(task_id,db)
    if result:
        return StreamingResponse(stream_tasks(task_id,db),media_type="application/x-ndjson")
    else:
        response.status_code=404
        return None
@router.get("/sse")
def get_sse():
    return StreamingResponse(sse(),media_type="text/event-stream")
@router.get("/tasks/{task_id}/sse")
def sse_task(request:Request,response:Response,task_id:int,db=Depends(get_db)):
    result = check_id(task_id,db)
    if result:
        return StreamingResponse(get_tasks_sse(request,task_id,db),media_type="text/event-stream")
    else:
        response.status_code=404
        return None