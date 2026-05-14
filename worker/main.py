import os
import time
import json
import redis

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

print("Iniciando Worker...")

while True:
    try:
        r = redis.from_url(REDIS_URL, decode_responses=True)
        r.ping()
        print("Conectado ao Redis.")
        break
    except redis.ConnectionError:
        time.sleep(2)

print("Aguardando tarefas...")

while True:
    try:
        item = r.brpop("task_queue", 0)
        if item:
            queue_name, task_data_json = item
            task = json.loads(task_data_json)
            
            print(f"Processando tarefa: {task['id']}")
            time.sleep(3)
            print(f"Tarefa {task['id']} concluída.")
    except Exception as e:
        print(f"Erro: {e}")
        time.sleep(1)
