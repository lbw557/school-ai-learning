from fastapi import FastAPI, Depends, Request, Query, Header,Response,APIRouter
from services.search import match_tasks

router = APIRouter()
@router.get("/task/search")
def search_tasks(request:Request,keyword:str=Query(min_length=1),limit:int=Query(default=5,ge=1,le=20),status:str=Query(default=None)):
    matches = match_tasks(request,keyword,limit,status)
    return matches