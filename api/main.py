import os
import time
import json
from fastapi import FastAPI, Request, Response
import redis

app = FastAPI()

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
r = redis.from_url(REDIS_URL, decode_responses=True)

RATE_LIMIT = 10
RATE_LIMIT_WINDOW = 60

@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    client_ip = request.client.host
    redis_key = f"rate_limit:{client_ip}"
    
    current_requests = r.incr(redis_key)
    
    if current_requests == 1:
        r.expire(redis_key, RATE_LIMIT_WINDOW)
        
    if current_requests > RATE_LIMIT:
        return Response(content="Rate limit excedido.", status_code=429)
        
    response = await call_next(request)
    return response

@app.get("/data")
def get_data(response: Response):
    cache_key = "app:data"
    cached_data = r.get(cache_key)
    
    if cached_data:
        response.headers["X-Cache"] = "HIT"
        return {"data": cached_data, "source": "cache"}
        
    time.sleep(2)
    fresh_data = "Dados gerados em: " + time.strftime("%H:%M:%S")
    r.setex(cache_key, 30, fresh_data)
    
    response.headers["X-Cache"] = "MISS"
    return {"data": fresh_data, "source": "database"}

@app.post("/process")
async def process_task(request: Request):
    body = await request.json()
    task_payload = {
        "id": int(time.time()),
        "data": body,
        "status": "queued"
    }
    r.lpush("task_queue", json.dumps(task_payload))
    return {"message": "Tarefa adicionada", "task_id": task_payload["id"]}

@app.get("/")
def home():
    return {"Message": "API Redis"}
