import time
from fastapi import Request
import json

from app.core.logger_config import logger


async def logger_middleware(request: Request, call_next):
    start_time = time.perf_counter()

    response = await call_next(request)
    duration = round((time.perf_counter() - start_time) * 1000, 2)

    logger.info({
        "method": request.method,
         "path": request.url.path,
         "status_code": response.status_code,
         "duration_ms": duration
         }
    )
    return response
