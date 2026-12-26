"""The pizza shop's server: one small shop that answers in REST, GraphQL and WebSocket, and takes the payment company's webhook.
Run: uvicorn shop:app --port 8000.  SIGNED=1 makes it check the webhook's signature."""
import asyncio, hashlib, hmac, json, os, time
import strawberry
from fastapi import FastAPI, HTTPException, Request, WebSocket
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse, Response
from pydantic import BaseModel
from strawberry.fastapi import GraphQLRouter
from data import FAVOURITES, PIZZAS, RATINGS, USER

app = FastAPI()
HERE = os.path.dirname(os.path.abspath(__file__))
ORDERS, LOG, SECRET = {}, [], b"whsec_lab_only"


class NewOrder(BaseModel):
    pizza: int
    quantity: int = 1


# ------------------------------------------------------------------ REST: every thing has an address
@app.get("/pizzas")
def pizzas():
    return list(PIZZAS.values())


@app.get("/pizzas/{pid}")
def pizza(pid: int):
    if pid not in PIZZAS:
        raise HTTPException(404, "No such pizza")
    return PIZZAS[pid]


@app.get("/pizzas/{pid}/rating")
def rating(pid: int):
    return {"pizza": pid, "stars": RATINGS[pid], "votes": 900 + pid * 37, "scale": 5}


@app.get("/users/7")
def user():
    return USER


@app.get("/users/7/favorites")
def favourites():
    return {"user": 7, "pizzas": FAVOURITES}


@app.post("/orders", status_code=201)
def order(o: NewOrder):
    oid = 41 + len(ORDERS)
    ORDERS[oid] = {"id": oid, "pizza": o.pizza, "quantity": o.quantity, "total": PIZZAS[o.pizza]["price"] * o.quantity, "status": "waiting for payment"}
    return JSONResponse(ORDERS[oid], 201, headers={"Location": f"/orders/{oid}"})


@app.get("/orders/{oid}")
def get_order(oid: int):
    if oid not in ORDERS:
        raise HTTPException(404, "No such order")
    return ORDERS[oid]


# ------------------------------------------------------------------ GraphQL: one address, and you say what you want
@strawberry.type
class Pizza:
    id: int

    @strawberry.field
    def name(self) -> str: return PIZZAS[self.id]["name"]

    @strawberry.field
    def price(self) -> int: return PIZZAS[self.id]["price"]

    @strawberry.field
    def stars(self) -> float: return RATINGS[self.id]


@strawberry.type
class User:
    @strawberry.field
    def first_name(self) -> str: return USER["first_name"]

    @strawberry.field
    def favorites(self) -> list[Pizza]: return [Pizza(id=i) for i in FAVOURITES]


@strawberry.type
class Query:
    @strawberry.field
    def user(self, id: int) -> User: return User()


app.include_router(GraphQLRouter(strawberry.Schema(Query)), prefix="/graphql")


# ------------------------------------------------------------------ the webhook: the payment company calls us
@app.post("/webhooks/payment")
async def paid(req: Request):
    body = await req.body()
    if os.environ.get("SIGNED"):
        want = hmac.new(SECRET, body, hashlib.sha256).hexdigest()
        if not hmac.compare_digest(want, req.headers.get("Pay-Signature", "")):
            LOG.append("webhook refused: wrong signature")
            return PlainTextResponse("wrong signature\n", 400)
    e = json.loads(body)
    ORDERS.setdefault(e["order"], {"id": e["order"]})["status"] = "paid, in the oven"
    LOG.append(f"order {e['order']} is paid -> in the oven")
    return PlainTextResponse("thanks\n")


@app.get("/log")
def log():
    return LOG


# ------------------------------------------------------------------ the rider: the same positions, asked for or sent
STEP, ROUTE = 5.0, [[8, 78], [20, 78], [32, 78], [32, 62], [32, 46], [46, 46], [60, 46], [60, 30], [60, 16], [74, 16], [86, 16], [86, 24]]
START = {}


def where(oid):
    START.setdefault(oid, time.time())
    n = min(int((time.time() - START[oid]) / STEP), len(ROUTE) - 1)
    return {"order": oid, "stop": n, "x": ROUTE[n][0], "y": ROUTE[n][1]}


@app.get("/orders/{oid}/rider")
def rider(oid: int):
    return where(oid)


@app.websocket("/orders/{oid}/live")
async def live(ws: WebSocket, oid: int):
    await ws.accept()

    async def send():
        last = -1
        while True:
            w = where(oid)
            if w["stop"] != last:
                last = w["stop"]
                await ws.send_text(json.dumps({"rider": [w["x"], w["y"]]}))
            await asyncio.sleep(0.1)
    task = asyncio.create_task(send())
    try:
        while True:
            m = await ws.receive_text()
            LOG.append("rider got: " + m)
            await asyncio.sleep(0.9)
            await ws.send_text(json.dumps({"rider_says": "OK, will do"}))
    except Exception:
        task.cancel()


@app.get("/favicon.ico")
def fav():
    return Response(status_code=204)


for page in ("app", "track", "lines"):
    app.get(f"/{page}")(lambda p=page: FileResponse(f"{HERE}/pages/{p}.html", headers={"Cache-Control": "no-store"}))
