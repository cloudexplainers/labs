"""Your notes app: a small JSON API in Flask, run by gunicorn behind nginx (lab for P216).

Every status code it sends is either Flask's own default (404 for an unknown path, 405 for a method a route doesn't
take, 400 for a body that isn't JSON, 500 for an exception) or one the code below chooses on purpose.
"""
import time

from flask import Flask, jsonify, redirect, request

app = Flask(__name__)
app.json.sort_keys = False

notes = {1: {"id": 1, "title": "buy milk"}, 2: {"id": 2, "title": "renew passport"}}
users = {"dev"}
TOKENS = {"dev-token": "dev", "admin-token": "admin"}   # made-up lab tokens


@app.get("/notes")
def list_notes():
    return jsonify(list(notes.values()))


@app.post("/notes")
def add_note():
    data = request.get_json()                            # not JSON at all: Flask answers 400 by itself
    title = str(data.get("title", "")).strip()
    if not title:
        return jsonify(error="title must not be empty"), 422
    nid = max(notes, default=0) + 1
    notes[nid] = {"id": nid, "title": title}
    return jsonify(notes[nid]), 201, {"Location": f"/notes/{nid}"}


@app.get("/notes/<int:nid>")
def get_note(nid):
    if nid not in notes:
        return jsonify(error=f"no note {nid}"), 404
    return jsonify(notes[nid])


@app.delete("/notes/<int:nid>")
def delete_note(nid):
    if notes.pop(nid, None) is None:
        return jsonify(error=f"no note {nid}"), 404
    return "", 204


@app.get("/notes/export")
def export_notes():
    # a bug: notes have no "tags" yet
    return "\n".join(f'{n["title"]},{n["tags"]}' for n in notes.values())


@app.get("/notes/report")
def report():
    time.sleep(10)                                       # a slow query
    return jsonify(notes=len(notes))


@app.get("/account")
def account():
    return redirect("/login")                            # not logged in: Flask's redirect() is a 302


@app.get("/login")
def login():
    return jsonify(page="log in here")


@app.get("/admin/stats")
def admin_stats():
    token = request.headers.get("Authorization", "").removeprefix("Bearer ")
    user = TOKENS.get(token)
    if user is None:
        return jsonify(error="log in first"), 401, {"WWW-Authenticate": "Bearer"}
    if user != "admin":
        return jsonify(error="admins only"), 403
    return jsonify(notes=len(notes), users=len(users))


@app.post("/signup")
def signup():
    name = request.get_json()["user"]
    if name in users:
        return jsonify(error=f"user {name} already exists"), 409
    users.add(name)
    return jsonify(user=name), 201


@app.post("/import")
def import_notes():
    rows = request.files["file"].read().count(b"\n") - 1     # minus the header line
    return jsonify(imported=rows), 201
