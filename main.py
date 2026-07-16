from fastapi import FastAPI
import redis
import os
import logging

import redis.exceptions

# Logging setup
log_file = '/app/logs/app.log'
log_dir = os.path.dirname(log_file)
try:
    os.makedirs(log_dir, exist_ok=True)
except Exception:
    # If /app/logs is not writable/creatable, fall back to a local directory
    log_file = os.path.join(os.getcwd(), 'logs', 'app.log')
    os.makedirs(os.path.dirname(log_file), exist_ok=True)

logging.basicConfig(filename=log_file, level=logging.INFO)

#Redis - Reaching another container
r = None
import sys
if 'pytest' not in sys.modules:
    try:
        r = redis.Redis(host=os.getenv("REDIS_HOST","redis-db"), port=6379, db=0, socket_connect_timeout=1, decode_responses=True)
        r.ping()
        print("Database reached")
        logging.info("Database reached")
        if not r.exists('hits'):
            r.set("hits", 0)
    except Exception as e:
        print("Unable to reach Database - app will continue without Redis")
        logging.error(f"Unable to reach Database: {e}")
        r = None
else:
    # In pytest, initialize a dummy Redis client without pinging to avoid DNS timeouts
    r = redis.Redis(host="localhost", port=6379, db=0, socket_connect_timeout=1, decode_responses=True)

app = FastAPI()
@app.get('/')
def index():
    return {"message":"Hello You All DLH Students"}

@app.get('/logs')
def write_log():
    logging.info("Coucou les amis")
    return {"message":"writing to /app/logs/app.log"}

@app.get('/vulnerability/{cmd}')
def run_cmd(cmd):
    eval(cmd)
    return {"message":"writing to /app/logs/app.log"}

@app.get('/hits')
def read_hit():
    if not r:
        return {"error": "Redis connection not established."}, 500  
    try:
        hits = r.incr("hits")
        return {"message": "This page has been viewed", "hits": hits}
    except redis.exceptions.ConnectionError as e:
        return {"error": f"Redis connection failed: {e}"}, 500