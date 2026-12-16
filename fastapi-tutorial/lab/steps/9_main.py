import time

from fastapi import Depends, FastAPI, HTTPException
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


class ItemPublic(BaseModel):
    id: int
    name: str
    price: float
    quantity: int


def get_item(item_id: int):
    if item_id not in ITEMS:
        raise HTTPException(status_code=404, detail="Item not found")
    return ITEMS[item_id]


@app.get("/")
def home():
    return {"message": "Inventory API is running"}


@app.get("/items", response_model=list[ItemPublic])
def list_items(max_price: float | None = None):
    items = list(ITEMS.values())
    if max_price is not None:
        items = [item for item in items if item["price"] <= max_price]
    return items


@app.get("/items/{item_id}", response_model=ItemPublic)
def read_item(item: dict = Depends(get_item)):
    return item


@app.post("/items", status_code=201, response_model=ItemPublic)
def create_item(item: Item):
    item_id = max(ITEMS) + 1
    ITEMS[item_id] = {"id": item_id, **item.model_dump()}
    return ITEMS[item_id]


@app.put("/items/{item_id}", response_model=ItemPublic)
def update_item(new: Item, item: dict = Depends(get_item)):
    item.update(new.model_dump())
    return item


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item: dict = Depends(get_item)):
    del ITEMS[item["id"]]


@app.get("/items/{item_id}/supplier")
def check_supplier(item: dict = Depends(get_item)):
    time.sleep(2)  # stands in for a slow call to your supplier's website
    return {"id": item["id"], "supplier": "checked"}
