import hashlib
import pickle
import time
from functools import wraps
from typing import Any, Callable, Dict, Tuple

from redis_client import redis_client


def _make_cache_key(func: Callable, args: Tuple[Any, ...], kwargs: Dict[str, Any], namespace: str) -> str:
    payload = pickle.dumps(
        (func.__module__, func.__name__, args, sorted(kwargs.items())),
        protocol=pickle.HIGHEST_PROTOCOL
    )
    digest = hashlib.sha256(payload).hexdigest()
    return f"{namespace}:{func.__module__}.{func.__name__}:{digest}"


def redis_cache(ttl_seconds: int = 30, min_seconds_to_cache: float = 5.0, namespace: str = "cache"):
    def decorator(func: Callable):
        @wraps(func)
        def wrapper(*args, **kwargs):
            key = _make_cache_key(func, args, kwargs, namespace)

            cached = redis_client.get(key)
            if cached is not None:
                data = pickle.loads(cached)
                ttl_left = int(redis_client.ttl(key))
                return {
                    "data": data,
                    "cache": {"hit": True, "ttl_seconds": ttl_left, "key": key}
                }

            start = time.perf_counter()
            data = func(*args, **kwargs)
            elapsed = time.perf_counter() - start

            stored = False
            if elapsed >= min_seconds_to_cache:
                redis_client.setex(key, int(ttl_seconds), pickle.dumps(data, protocol=pickle.HIGHEST_PROTOCOL))
                stored = True

            return {
                "data": data,
                "cache": {
                    "hit": False,
                    "stored": stored,
                    "ttl_seconds": ttl_seconds if stored else None,
                    "elapsed_seconds": round(elapsed, 3),
                    "key": key
                }
            }
        return wrapper
    return decorator
