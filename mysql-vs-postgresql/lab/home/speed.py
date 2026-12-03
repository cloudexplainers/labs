"""The same small work on both servers, from this laptop: lookups by id, and inserts with one commit each.

Each test runs 3 times per server; the middle (median) run is printed. Default settings on both servers, plus a
second MySQL from the same image with one change: --skip-log-bin.
"""
import random
import statistics
import time

import psycopg2
import pymysql

LOOKUPS, INSERTS = 10_000, 2_000


def servers():
    my = pymysql.connect(read_default_file="~/.my.cnf", autocommit=True)
    # the same MySQL image started with --skip-log-bin: no binary log (the log replication reads)
    nb = pymysql.connect(read_default_file="~/.my.cnf", host="mysql-nobinlog", autocommit=True)
    pg = psycopg2.connect("")
    pg.autocommit = True
    return {"MySQL": my, "PostgreSQL": pg, "MySQL, no binlog": nb}


def lookups(conn):
    cur, rng = conn.cursor(), random.Random(7)
    t = time.perf_counter()
    for _ in range(LOOKUPS):
        cur.execute("SELECT name, price FROM products WHERE id = %s", (rng.randint(1, 10_000),))
        cur.fetchone()
    return time.perf_counter() - t


def inserts(conn):
    cur = conn.cursor()
    t = time.perf_counter()
    for i in range(INSERTS):
        cur.execute("INSERT INTO visits (page) VALUES (%s)", (f"/product/{i}",))
    return time.perf_counter() - t


s = servers()
for name, test, n in (("lookups by id", lookups, LOOKUPS), ("inserts, one commit each", inserts, INSERTS)):
    print(f"{n:,} {name} (middle of 3 runs)")
    for label, conn in s.items():
        secs = statistics.median(test(conn) for _ in range(3))
        print(f"  {label:<16} {secs:5.2f} s   {secs / n * 1000:.2f} ms each")
