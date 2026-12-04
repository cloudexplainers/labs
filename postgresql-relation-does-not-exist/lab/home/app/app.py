"""Your app: list the shop's orders. It reads its database address from .env, like most apps."""
import psycopg2

env = dict(line.strip().split("=", 1) for line in open(".env") if "=" in line)
conn = psycopg2.connect(env["DATABASE_URL"])
cur = conn.cursor()
cur.execute("SELECT id, item, total FROM orders ORDER BY id")
for row in cur.fetchall():
    print(*row)
