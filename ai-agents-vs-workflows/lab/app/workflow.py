"""The workflow: your code decides every step. The model only writes the reply."""
import json
import re

import store
from llm import chat

REPLY = ("You write replies for an online store's support team. Use only the order facts given. "
         "Answer in two or three short sentences.")


def run(ticket, meter, trace):
    # Step 1, your code: find the order number (four digits).
    order_id = re.search(r"\d{4}", ticket).group()
    trace.append(("code", "find order number", order_id))
    # Step 2, your code: look the order up. Always the same tool, always once.
    order = store.get_order(order_id)
    trace.append(("code", "get_order", order))
    # Step 3, the model: write the reply from those facts.
    facts = json.dumps(order)
    out = chat(meter, [{"role": "system", "content": REPLY},
                       {"role": "user", "content": f"Customer message: {ticket}\nOrder facts: {facts}"}])
    trace.append(("model", "write reply", None))
    return out["content"].strip()
