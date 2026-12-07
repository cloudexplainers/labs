"""Your app: a small Flask page that counts visits in its database, db (Redis)."""
import redis
from flask import Flask

app = Flask(__name__)
db = redis.Redis(host="db", port=6379, socket_connect_timeout=2)


@app.get("/")
def home():
    try:
        return f"Hello! Visit number {db.incr('visits')}\n"
    except redis.exceptions.ConnectionError as e:
        return f"Can't reach the database: {e}\n"
