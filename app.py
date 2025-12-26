from flask import Flask, jsonify, request
import time

from rate_limiter import rate_limit
from cache import redis_cache

app = Flask(__name__)


@app.get("/")
def home():
    return jsonify({
        "message": "OK",
        "endpoints": {
            "rate_limited_1_per_5s": "/limited/once-5s",
            "rate_limited_2_per_15s": "/limited/twice-15s",
            "rate_limited_stacked": "/limited/combo",
            "cached_slow_function": "/slow-add?x=10&y=5"
        }
    })


# ---- Practice 2.1: Custom Redis-based rate limiter ----

@app.get("/limited/once-5s")
@rate_limit(1, 5)
def limited_once_5s():
    return jsonify({"message": "You passed: 1 request per 5 seconds"})


@app.get("/limited/twice-15s")
@rate_limit(2, 15)
def limited_twice_15s():
    return jsonify({"message": "You passed: 2 requests per 15 seconds"})


@app.get("/limited/combo")
@rate_limit(1, 5)
@rate_limit(2, 15)
def limited_combo():
    return jsonify({"message": "You passed: stacked limits (1/5s AND 2/15s)"})


# Practice 2.2: Cache slow functions (>5 seconds) with TTL=30s

@redis_cache(ttl_seconds=30, min_seconds_to_cache=5.0)
def slow_add(x: int, y: int):
    # Simulate expensive computation (>5 seconds)
    time.sleep(6)
    return {"x": x, "y": y, "sum": x + y}


@app.get("/slow-add")
def slow_add_endpoint():
    x = int(request.args.get("x", "10"))
    y = int(request.args.get("y", "5"))
    result = slow_add(x, y)
    return jsonify(result)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)
