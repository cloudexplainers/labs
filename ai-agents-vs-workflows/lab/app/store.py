"""A small online store's data, and the tools the model may use to read it.

Everything here is made-up sample data for the lab: no real customers or orders.
"""
import os

ORDERS = {
    "4817": {"item": "Halo Desk Lamp", "sku": "LMP-200", "price": 42, "status": "shipped",
             "carrier": "UPS", "eta": "Dec 23", "customer": "C-1001"},
    "4818": {"item": "Key One Keyboard", "sku": "KBD-100", "price": 59, "status": "processing",
             "ships": "tomorrow", "customer": "C-1002"},
    "4819": {"item": "Arc Desk Lamp", "sku": "LMP-210", "price": 39, "status": "delivered",
             "delivered": "Dec 18", "customer": "C-1003"},
    "4820": {"item": "Cable Kit", "sku": "CBL-050", "price": 18, "status": "shipped",
             "carrier": "USPS", "eta": "Dec 22", "customer": "C-1004"},
    "4822": {"item": "Laptop Stand", "sku": "STD-300", "price": 35, "status": "out for delivery",
             "carrier": "FedEx", "eta": "today", "customer": "C-1005"},
    "4821": {"item": "Halo Desk Lamp", "sku": "LMP-200", "price": 42, "status": "delivered",
             "delivered": "Dec 16", "customer": "C-1009"},
    "4823": {"item": "Key One Keyboard", "sku": "KBD-100", "price": 59, "status": "delivered",
             "delivered": "Dec 12", "days_since_delivery": 9, "discount": "10% off code WINTER10", "customer": "C-1010"},
    "4824": {"item": "Laptop Stand", "sku": "STD-300", "price": 35, "status": "delivered",
             "delivered": "Nov 14", "days_since_delivery": 37, "customer": "C-1011"},
    "4825": {"item": "Cable Kit", "sku": "CBL-050", "price": 18, "status": "shipped",
             "carrier": "UPS", "customer": "C-1012"},
}

INVENTORY = {
    "LMP-200": {"name": "Halo Desk Lamp", "price": 42, "in_stock": 0},
    "LMP-210": {"name": "Arc Desk Lamp", "price": 39, "in_stock": 12},
    "LMP-220": {"name": "Beam LED Lamp", "price": 48, "in_stock": 5},
    "LMP-400": {"name": "Studio Floor Lamp", "price": 64, "in_stock": 3},
    "KBD-100": {"name": "Key One Keyboard", "price": 59, "in_stock": 20},
    "KBD-110": {"name": "Key One Compact", "price": 55, "in_stock": 7},
    "STD-300": {"name": "Laptop Stand", "price": 35, "in_stock": 14},
    "CBL-050": {"name": "Cable Kit", "price": 18, "in_stock": 40},
}

CATEGORIES = {"lamp": ["LMP-200", "LMP-210", "LMP-220", "LMP-400"], "keyboard": ["KBD-100", "KBD-110"],
              "stand": ["STD-300"], "cable": ["CBL-050"]}

CUSTOMERS = {
    "C-1001": {"past_orders": 1, "member": False}, "C-1002": {"past_orders": 2, "member": False},
    "C-1003": {"past_orders": 1, "member": False}, "C-1004": {"past_orders": 3, "member": True},
    "C-1005": {"past_orders": 1, "member": False}, "C-1009": {"past_orders": 4, "member": False},
    "C-1010": {"past_orders": 2, "member": False}, "C-1011": {"past_orders": 6, "member": True},
    "C-1012": {"past_orders": 1, "member": False},
}

POLICIES = {
    "express shipping": "Express shipping is free for customers with 3 or more past orders.",
    "damaged items": "Damaged items are replaced for free, or refunded if the item is out of stock.",
    "exchanges": "Exchanges within 30 days of delivery keep the original discount.",
    "returns": "Returns are accepted within 30 days of delivery, or 60 days for members.",
}


def get_order(order_id):
    order = ORDERS.get(str(order_id).lstrip("#"))
    return {"order_id": str(order_id).lstrip("#"), **order} if order else {"error": f"no order {order_id}"}


def check_inventory(sku):
    item = INVENTORY.get(sku)
    return {"sku": sku, **item} if item else {"error": f"no product {sku}"}


def search_products(category, max_price=None):
    found = []
    for sku in CATEGORIES.get(str(category).lower().rstrip("s"), []):
        item = INVENTORY[sku]
        if max_price is None or item["price"] <= float(max_price):
            found.append({"sku": sku, **item})
    return {"results": found}


def get_customer(customer_id):
    c = CUSTOMERS.get(customer_id)
    return {"customer_id": customer_id, **c} if c else {"error": f"no customer {customer_id}"}


def lookup_policy(topic):
    topic = str(topic).lower()
    for key, text in POLICIES.items():
        if key in topic or topic in key or key.split()[0] in topic:
            return {"topic": key, "policy": text}
    return {"error": f"no policy about {topic}", "topics": list(POLICIES)}


def track_package(order_id):
    # The carrier's tracking service. In the lab you can switch it off (CARRIER_DOWN=1) to see what an agent does
    # when a tool keeps failing.
    if os.environ.get("CARRIER_DOWN") == "1":
        return {"error": "Temporary timeout - try again"}
    order = ORDERS.get(str(order_id).lstrip("#"))
    if not order:
        return {"error": f"no order {order_id}"}
    return {"order_id": str(order_id).lstrip("#"), "last_scan": "Dec 14, Memphis hub", "status": order["status"]}


def issue_refund(order_id, amount):
    # A write: it changes money. Never runs in the lab without a person saying yes (see agent.py).
    return {"refunded": float(amount), "order_id": str(order_id).lstrip("#")}


FUNCTIONS = {f.__name__: f for f in (get_order, check_inventory, search_products, get_customer, lookup_policy,
                                     track_package, issue_refund)}
WRITES = {"issue_refund"}


def _tool(name, description, props, required):
    return {"type": "function", "function": {"name": name, "description": description, "parameters": {
        "type": "object", "properties": props, "required": required}}}


S = {"type": "string"}
TOOLS = [
    _tool("get_order", "Look up an order: item, sku, price, status, dates and customer id.", {"order_id": S}, ["order_id"]),
    _tool("check_inventory", "How many of a product (by sku) are in stock, and its price.", {"sku": S}, ["sku"]),
    _tool("search_products", "Find products in a category (lamp, keyboard, stand, cable), optionally under a max price.",
          {"category": S, "max_price": {"type": "number"}}, ["category"]),
    _tool("get_customer", "A customer's number of past orders and membership.", {"customer_id": S}, ["customer_id"]),
    _tool("lookup_policy", "Read a store policy: express shipping, damaged items, exchanges, returns.", {"topic": S}, ["topic"]),
    _tool("track_package", "Ask the carrier where a shipped package is now.", {"order_id": S}, ["order_id"]),
    _tool("issue_refund", "Refund money to the customer for an order.", {"order_id": S, "amount": {"type": "number"}},
          ["order_id", "amount"]),
]
