import os

import psycopg2
from flask import Flask

app = Flask(__name__)


@app.get("/")
def home():
    conn = psycopg2.connect(os.environ["DATABASE_URL"])
    with conn, conn.cursor() as cur:
        cur.execute("SHOW server_version")
        version = cur.fetchone()[0]
    conn.close()
    return f"Hello from myapp! PostgreSQL {version}\n"
