from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.settings import settings
from app.routers import (
    events,
    stats
)
from app.middlewares.logger_middleware import logger_middleware


app = FastAPI(debug=True)


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.middleware("http")(logger_middleware)

app.include_router(events.router)
app.include_router(stats.router)