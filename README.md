# Redis Homework (Flask) — Practice 2.1 + 2.2

This repository contains a small Flask application using Redis for:
- Practice 2.1: Custom rate limiter (from scratch) using Redis + decorators
- Practice 2.2: Custom caching mechanism for slow functions (>= 5 seconds) with TTL = 30 seconds

---

## Project Structure

```text
redis_hw/
├── app.py
├── redis_client.py
├── rate_limiter.py
├── cache.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## Requirements

- Python 3.10+
- Redis running on localhost:6379
- Optional: Docker (if you run Redis in Docker)

---

## 1) Run Redis

macOS (Homebrew)

brew install redis

brew services start redis
redis-cli ping

Expected: PONG

---

## 2) Setup Python Environment

---

## 3) Environment Variables

Copy .env.example -> .env

cp .env.example .env

Default value in .env:

REDIS_URL=redis://localhost:6379/0

---

## 4) Run the Flask App

python app.py

App will be available at:
http://127.0.0.1:5000/

---

## Endpoints

GET /

Returns JSON with available endpoints

---

## Practice 2.1 — Rate Limiter (Redis + Decorators)

GET /limited/once-5s

Limit: 1 request per 5 seconds

GET /limited/twice-15s

Limit: 2 requests per 15 seconds

GET /limited/combo

Stacked limits at the same time:
- 1 request per 5 seconds
- 2 requests per 15 seconds

If a limit is exceeded:
- HTTP 429 Too Many Requests
- JSON error response
- Retry-After header is returned

---

## Practice 2.2 — Caching Slow Functions (Redis cache + TTL = 30s)

GET /slow-add?x=10&y=5

Behavior:
- The function sleeps ~6 seconds (simulates heavy computation)
- Cache is stored only if execution time >= 5 seconds
- Repeating the same call with the same arguments within 30 seconds returns cached result instantly
- Cache TTL is 30 seconds

---

## Demo Commands (How to Show It Works)

A) Rate limit demo (2.1)

1 request per 5 seconds:

- curl -i http://127.0.0.1:5000/limited/once-5s

- curl -i http://127.0.0.1:5000/limited/once-5s

Expected:
- First: 200 OK
- Second (immediately): 429 Too Many Requests

2 requests per 15 seconds:

- curl -i http://127.0.0.1:5000/limited/twice-15s
- curl -i http://127.0.0.1:5000/limited/twice-15s
- curl -i http://127.0.0.1:5000/limited/twice-15s

Expected:
- First two: 200 OK
- Third: 429 Too Many Requests

Stacked decorators:

- curl -i http://127.0.0.1:5000/limited/combo
- curl -i http://127.0.0.1:5000/limited/combo

Expected:
- You will hit the 1 per 5 seconds limit quickly -> 429

B) Cache demo (2.2)

First call should take ~6 seconds, second call should be instant:

time curl -s "http://127.0.0.1:5000/slow-add?x=10&y=5" | python -m json.tool
time curl -s "http://127.0.0.1:5000/slow-add?x=10&y=5" | python -m json.tool

Expected:
- First: cache.hit = false (slow)
- Second: cache.hit = true (fast)
- ttl_seconds decreases while cached

---

## Notes

- Rate limiter is implemented from scratch using Redis counters and a decorator.
- Cache is implemented from scratch using Redis SETEX (set + expiration).
- No Flask-Limiter or Flask-Caching libraries are used.

---

## Author

Mubarakov Islam
