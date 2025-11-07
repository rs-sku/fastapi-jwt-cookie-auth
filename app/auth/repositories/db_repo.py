from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.models import User


class DbRepo:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def save_user(self, user_data: dict[str, str]) -> User:
        user = User(**user_data)
        self._session.add(user)

        await self._session.commit()
        await self._session.refresh(user)
        return user

    async def get_user_by_id(self, user_id: int) -> Optional[User]:
        return await self._session.get(User, user_id)

    async def get_user_by_username(self, username: str) -> Optional[User]:
        stmt = select(User).filter_by(username=username)
        res = await self._session.execute(stmt)
        return res.scalar_one_or_none()
