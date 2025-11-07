from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from app.auth.dependencies import AuthDep, DbServiceDep
from app.auth.schemas import (
    LoginUserRequestSchema,
    RegisterUserRequestSchema,
    UserResponseSchema,
)
from app.auth.security import create_token

auth_router = APIRouter(prefix="/api/v1/auth")


@auth_router.post("/register", response_model=UserResponseSchema, status_code=201)
async def register(body: RegisterUserRequestSchema, db_service: DbServiceDep) -> UserResponseSchema:
    return await db_service.save_user(body)


@auth_router.post("/login", status_code=201)
async def login(request: Request, body: LoginUserRequestSchema, db_service: DbServiceDep) -> JSONResponse:
    user = await db_service.get_user_by_credentials(body)
    redis_service = request.app.state.redis_service

    access_token = create_token(user.id)
    access_uuid = redis_service.set_token(access_token)
    refresh_token = create_token(user.id, False)
    refresh_uuid = redis_service.set_token(refresh_token, False)

    response = JSONResponse(content={"message": "Logged in successfully"}, status_code=201)
    response.set_cookie("access_uuid", access_uuid, httponly=True)
    response.set_cookie("refresh_uuid", refresh_uuid, httponly=True)

    return response


@auth_router.post("/logout", status_code=200)
async def logout(request: Request) -> JSONResponse:
    redis_service = request.app.state.redis_service
    access_uuid = request.cookies.get("access_uuid")
    refresh_uuid = request.cookies.get("refresh_uuid")

    redis_service.del_token(access_uuid)
    redis_service.del_token(refresh_uuid, False)

    response = JSONResponse(content={"message": "Logged out successfully"}, status_code=200)
    response.delete_cookie("access_uuid")
    response.delete_cookie("refresh_uuid")
    return response


@auth_router.get("/me", response_model=UserResponseSchema, status_code=200)
async def me(request: Request, db_service: DbServiceDep, auth_dep: AuthDep) -> UserResponseSchema:
    return auth_dep if auth_dep else await db_service.get_user_by_id(request.state.user_id)
