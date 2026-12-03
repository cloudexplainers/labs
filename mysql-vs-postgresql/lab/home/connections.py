"""Opens up to N connections to one server (mysql or postgres), as the app would, and holds them open.

python3 connections.py <mysql|postgres> <N> [hold seconds]
Prints how many opened and, if the server refused one, its exact error. Credentials: ~/.my.cnf and ~/.pgpass.
"""
import sys
import time

server, want = sys.argv[1], int(sys.argv[2])
hold = float(sys.argv[3]) if len(sys.argv) > 3 else 0
if server == "mysql":
    import pymysql
    def connect():
        return pymysql.connect(read_default_file="~/.my.cnf")
else:
    import psycopg2
    def connect():
        return psycopg2.connect("")          # PGHOST, PGUSER, PGDATABASE and ~/.pgpass
open_, error = [], None
for _ in range(want):
    try:
        open_.append(connect())
    except Exception as e:                   # the server's own refusal, word for word
        error = str(e).strip().splitlines()[0]
        error = error[error.find("FATAL:"):] if "FATAL:" in error else error   # psycopg2 puts the address first
        break
print(f"{server}: {len(open_)} of {want} connections open")
if error:
    print(f"connection {len(open_) + 1}: {error}")
if hold:
    time.sleep(hold)
