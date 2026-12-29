from starlette.responses import JSONResponse

from exceptions import TaskNotFound,InternalServerError

def exception_handler(app):
    @app.exception_handler(TaskNotFound)
    async def task_not_found_handler(request, exc):
        return JSONResponse(status_code=404, content={
    "code": "TASK_NOT_FOUND",
    "message": str(exc),
    "request_id": request.state.request_id
})
    @app.exception_handler(InternalServerError)
    async def internal_server_error(request, exc):
        return JSONResponse(status_code=500, content={
    "code": "INTERNAL_SERVER_ERROR",
    "message": str(exc),
    "request_id": request.state.request_id
})