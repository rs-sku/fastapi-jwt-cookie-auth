import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

import uvicorn
from fastapi import FastAPI, HTTPException
from redis import Redis

from app.auth.repositories.redis_repo import RedisRepo
from app.auth.routers import auth_router
from app.auth.services.redis_service import RedisService
from app.core.db_init import close_orm, init_orm
from app.core.exception_handler import http_exception_handler
from app.core.settings import Settings

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator:
    logger.info("Startup")
    try:
        await init_orm()
        logger.info("Db initialized")
        app.state.redis_service = RedisService(RedisRepo(Redis(Settings.REDIS_HOST, Settings.REDIS_PORT)))
        yield
    finally:
        logger.info("Shutdown")
        await close_orm()


app = FastAPI(lifespan=lifespan)
app.add_exception_handler(HTTPException, http_exception_handler)
app.include_router(auth_router)

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    uvicorn.run(app, host="0.0.0.0")
