"""The hybrid: a workflow, with one agent step only where the path can't be written down in advance."""
import json

import agent
import store
from llm import chat

ROUTE = ("Find the order number in the customer's message, and say whether they only ask where the order is "
         "(its status or delivery date) or ask for anything more.")
ROUTE_SCHEMA = {"type": "object", "properties": {"order_id": {"type": "string"}, "status_only": {"type": "boolean"}},
                "required": ["order_id", "status_only"]}
REPLY = ("You write replies for an online store's support team. Use only the order facts given. "
         "Answer in two or three short sentences.")
READ_ONLY = [t for t in store.TOOLS if t["function"]["name"] not in store.WRITES]


def run(ticket, meter, trace):
    # Step 1, the model: the order number, and is this a plain status question?
    out = chat(meter, [{"role": "system", "content": ROUTE}, {"role": "user", "content": ticket}], schema=ROUTE_SCHEMA)
    route = json.loads(out["content"])
    order_id = str(route.get("order_id", "")).lstrip("#")
    status_only = route.get("status_only") in (True, "true")
    trace.append(("model", "route", f"order {order_id}, {'status only' if status_only else 'needs more'}"))
    # Step 2, your code: look the order up.
    order = store.get_order(order_id)
    trace.append(("code", "get_order", order))
    facts = json.dumps(order)
    if status_only:
        # Step 3, the model: the same reply step as the workflow.
        out = chat(meter, [{"role": "system", "content": REPLY},
                           {"role": "user", "content": f"Customer message: {ticket}\nOrder facts: {facts}"}])
        trace.append(("model", "write reply", None))
        return out["content"].strip()
    # Step 3, one scoped agent: read-only tools, at most 6 model calls, then a person.
    trace.append(("code", "agent step: read-only tools, max_steps=6", None))
    return agent.run(ticket, meter, trace, max_steps=6, tools=READ_ONLY, context=f"Order facts: {facts}")
