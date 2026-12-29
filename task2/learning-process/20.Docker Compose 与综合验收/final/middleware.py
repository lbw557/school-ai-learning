import json
import logging
import uuid
import time
from fastapi import Request
from fastapi.responses import JSONResponse

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger(__name__)

async def my_middleware(request:Request,call_next):
    request.state.request_id = str(uuid.uuid4())
    request_id=request.state.request_id
    start=time.perf_counter()
    try:
        response = await call_next(request)
        response.headers["X-Request-Id"] = request_id
        duration = time.perf_counter()-start
        if response.status_code//100 == 2 :
            logging_data={
"level": "INFO",
"request_id": request_id,
"method": request.method,
"path": request.url.path,
"status_code": response.status_code,
"duration_ms": round(duration * 1000, 2)}
            logging.info(json.dumps(logging_data))
        elif response.status_code//100 == 4:
            logging_data = {
                "level": "WARNING",
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "duration_ms": round(duration * 1000, 2)}
            logging.warning(json.dumps(logging_data))
        else:
            logging_data = {
                "level": "ERROR",
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "duration_ms": round(duration * 1000, 2)}
            logging.error(json.dumps(logging_data))
        return response
    except Exception as e:
        duration = time.perf_counter()-start
        logging_data = {"level": "ERROR",
                "request_id": request_id,
                "method": request.method,
                "path": request.url.path,
                "status_code": 500,
                "duration_ms": round(duration * 1000, 2)}
        logger.error(json.dumps(logging_data))
        return JSONResponse(status_code=500, content={
            "code": "INTERNAL_SERVER_ERROR",
            "message": "Internal server error",
            "request_id": request.state.request_id
        },headers={"X-Request-Id": request_id})
