from typing import Any, Optional

from redis import Redis


class RedisRepo:
    def __init__(self, r: Redis) -> None:
        self._r = r

    def set_val(self, key: Any, val: Any, ex: int) -> None:
        self._r.set(key, val, ex)

    def get_val(self, key: Any) -> Optional[Any]:
        return self._r.get(key)

    def del_key(self, key: Any) -> None:
        self._r.delete(key)
