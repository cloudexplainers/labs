from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

ITEMS = {
    1: {"id": 1, "name": "Keyboard", "price": 49.99, "quantity": 12, "cost": 31.0},
    2: {"id": 2, "name": "Mouse", "price": 19.99, "quantity": 30, "cost": 8.5},
}


class Item(BaseModel):
    name: str
    price: float
    quantity: int
    cost: float


@app.get("/")
def home():
    return {"message": "Inventory API is running"}


@app.get("/items/{item_id}")
def read_item(item_id: int):
    if item_id not in ITEMS:
        raise HTTPException(status_code=404, detail="Item not found")
    return ITEMS[item_id]


@app.post("/items", status_code=201)
def create_item(item: Item):
    item_id = max(ITEMS) + 1
    ITEMS[item_id] = {"id": item_id, **item.model_dump()}
    return ITEMS[item_id]
