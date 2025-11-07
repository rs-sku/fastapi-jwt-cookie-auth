from datetime import datetime, timedelta, timezone

import jwt
from passlib.hash import argon2

from app.core.settings import Settings


def get_hash(value: str) -> str:
    return argon2.hash(value)


def verify_hash(plain_value: str, hashed_value: str) -> bool:
    return argon2.verify(plain_value, hashed_value)


def create_token(user_id: int, is_access: bool = True) -> str:
    ttl = timedelta(minutes=Settings.ACCESS_TTL) if is_access else timedelta(days=Settings.REFRESH_TTL)
    payload = {"user_id": user_id, "exp": datetime.now(timezone.utc) + ttl}
    return jwt.encode(payload, Settings.SECRET_KEY, Settings.ALGORITHM)


def decode_token(token: str) -> dict[str, str]:
    return jwt.decode(token, Settings.SECRET_KEY, algorithms=[Settings.ALGORITHM])
