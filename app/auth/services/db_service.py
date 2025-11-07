from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError

from app.auth.models import User
from app.auth.repositories.db_repo import DbRepo
from app.auth.schemas import (
    LoginUserRequestSchema,
    RegisterUserRequestSchema,
    UserResponseSchema,
)
from app.auth.security import get_hash, verify_hash


class DbService:
    def __init__(self, repo: DbRepo) -> None:
        self._repo = repo

    async def save_user(self, data: RegisterUserRequestSchema) -> UserResponseSchema:
        validated_data = data.model_dump()
        validated_data["password"] = get_hash(validated_data["password"])

        try:
            user = await self._repo.save_user(validated_data)
            return UserResponseSchema.model_validate(user, from_attributes=True)
        except IntegrityError:
            raise HTTPException(status_code=409, detail="Username already exists")

    async def get_user_by_id(self, user_id: int) -> UserResponseSchema:
        user = await self._repo.get_user_by_id(user_id)
        if user is None:
            raise HTTPException(status_code=404, detail="User not found")
        return UserResponseSchema.model_validate(user, from_attributes=True)

    async def get_user_by_credentials(self, credentials: LoginUserRequestSchema) -> User:
        validated_data = credentials.model_dump()
        username, password = (
            validated_data["username"],
            validated_data["password"],
        )

        user = await self._repo.get_user_by_username(username)

        if user is None:
            raise HTTPException(status_code=409, detail="User not found")

        hashed_password = user.password
        if not verify_hash(password, hashed_password):
            raise HTTPException(status_code=403, detail="Invalid password")

        return user
