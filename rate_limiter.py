import time
from functools import wraps
from typing import Callable, Optional, Tuple

from flask import request, jsonify
from redis_client import redis_client


_LUA_INCR_EXPIRE = """
local current = redis.call("INCR", KEYS[1])
if current == 1 then
  redis.call("EXPIRE", KEYS[1], ARGV[1])
end
local ttl = redis.call("TTL", KEYS[1])
return {current, ttl}
"""


def get_client_ip() -> str:
    xff = request.headers.get("X-Forwarded-For", "")
    if xff:
        return xff.split(",")[0].strip()
    return request.remote_addr or "unknown"


def _hit_redis(key: str, period_seconds: int) -> Tuple[int, int]:
    current, ttl = redis_client.eval(_LUA_INCR_EXPIRE, 1, key, int(period_seconds))
    return int(current), int(ttl)


def rate_limit(calls: int, period_seconds: int, *, key_func: Optional[Callable[[], str]] = None):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            identity = key_func() if key_func else get_client_ip()
            endpoint = request.endpoint or fn.__name__

            window = int(time.time() // period_seconds)
            key = f"rl:{endpoint}:{identity}:{calls}:{period_seconds}:{window}"

            current, ttl = _hit_redis(key, period_seconds)

            if current > calls:
                retry_after = ttl if ttl > 0 else period_seconds
                resp = jsonify({
                    "error": "rate_limit_exceeded",
                    "endpoint": endpoint,
                    "limit": f"{calls} per {period_seconds} seconds",
                    "retry_after_seconds": retry_after
                })
                resp.status_code = 429
                resp.headers["Retry-After"] = str(retry_after)
                return resp

            return fn(*args, **kwargs)

        return wrapper
    return decorator
