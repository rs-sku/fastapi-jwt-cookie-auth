from typing import Optional
from uuid import UUID, uuid4

from app.auth.repositories.redis_repo import RedisRepo
from app.core.settings import Settings


class RedisService:
    def __init__(self, repo: RedisRepo) -> None:
        self._repo = repo

    def set_token(self, token: str, is_access: bool = True) -> UUID:
        token_type = "access" if is_access else "refresh"
        ex = Settings.ACCESS_TTL * 86400 if is_access else Settings.REFRESH_TTL * 60
        uuid_ = uuid4()

        self._repo.set_val(f"{token_type}:{uuid_}", token, ex)
        return uuid_

    def get_token(self, uuid_: UUID, is_access: bool = True) -> Optional[str]:
        token_type = "access" if is_access else "refresh"
        return self._repo.get_val(f"{token_type}:{uuid_}")

    def del_token(self, uuid_: UUID, is_access: bool = True) -> None:
        token_type = "access" if is_access else "refresh"
        self._repo.del_key(f"{token_type}:{uuid_}")
