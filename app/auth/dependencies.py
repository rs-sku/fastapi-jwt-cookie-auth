import logging
from typing import Annotated

import jwt
from fastapi import Depends, Request, Response
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.repositories.db_repo import DbRepo
from app.auth.security import (
    create_token,
    decode_token,
)
from app.auth.services.db_service import DbService
from app.core.dependencies import get_session

logger = logging.getLogger(__name__)


def get_db_repo(session: AsyncSession = Depends(get_session)) -> DbRepo:
    return DbRepo(session)


def get_db_service(repo: DbRepo = Depends(get_db_repo)) -> DbService:
    return DbService(repo)


async def auth_dep(request: Request, response: Response) -> bool | JSONResponse:
    logger.info("Processing protected route")

    redis_service = request.app.state.redis_service
    access_uuid = request.cookies.get("access_uuid")
    access_token = redis_service.get_token(access_uuid)

    if access_token:
        try:
            access_token_data = decode_token(access_token)
            user_id = access_token_data["user_id"]
            logger.info(f"User {user_id} using access token")
            request.state.user_id = user_id
            return
        except (jwt.DecodeError, jwt.InvalidSignatureError):
            return JSONResponse(status_code=401, content="Invalid access token")
        except jwt.ExpiredSignatureError:
            logger.error("Access token has expired but was not removed from redis")

    refresh_uuid = request.cookies.get("refresh_uuid")
    refresh_token = redis_service.get_token(refresh_uuid, False)

    if refresh_token:
        try:
            refresh_token_data = decode_token(refresh_token)
        except jwt.ExpiredSignatureError:
            return JSONResponse(status_code=401, content="Refresh token has expired")
        except jwt.InvalidTokenError:
            return JSONResponse(status_code=401, content="Invalid refresh token")

        user_id = refresh_token_data["user_id"]
        logger.info(f"User {user_id} using refresh token")

        request.state.user_id = user_id
        new_access_token = create_token(user_id)
        new_access_uuid = redis_service.set_token(new_access_token)
        response.set_cookie("access_uuid", new_access_uuid, httponly=True)
        logger.info(f"New access token set to user {user_id}")

        return

    return JSONResponse(status_code=401, content={"detail": "Unauthorized"})


async def get_auth_dep(request: Request, response: Response) -> JSONResponse | bool:
    return await auth_dep(request, response)


DbServiceDep = Annotated[DbService, Depends(get_db_service)]
AuthDep = Annotated[None, Depends(get_auth_dep)]
