from fastapi import FastAPI, Depends, Request, Query, Header,Response,APIRouter
from starlette.responses import JSONResponse
from database import check_database
router = APIRouter()
@router.get("/health")
def health():
    result=check_database()
    if not result:#检查数据库连接
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "database": "down"
            }
        )
    return JSONResponse(
            status_code=200,
            content={
                "status": "healthy",
                "database": "up"
            })