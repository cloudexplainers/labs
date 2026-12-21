"""The agent: the model decides the next step, in a loop, until it decides it is done."""
import json

import store
from llm import chat

SYSTEM = ("You are a support agent for an online store. Use the tools to check every fact your answer depends on; "
          "never guess. Keep working until you can fully answer the customer, then reply in two or three short "
          "sentences.")
LAB_CAP = 10        # the lab's own emergency stop, so a run with no limit can't spin forever
HANDOFF = "I couldn't finish this one, so I've passed it to a person on our team."


def run(ticket, meter, trace, max_steps=None, tools=None, context=None, approve_writes=False):
    tools = tools if tools is not None else store.TOOLS
    messages = [{"role": "system", "content": SYSTEM}]
    if context:
        messages.append({"role": "system", "content": context})
    messages.append({"role": "user", "content": ticket})
    limit = max_steps or LAB_CAP
    for _ in range(limit):
        message = chat(meter, messages, tools=tools)
        calls = message.get("tool_calls") or []
        if not calls:
            trace.append(("model", "reply", None))
            return message.get("content", "").strip()
        messages.append(message)
        step = []
        trace.append(("tools", step))
        for call in calls:
            name = call["function"]["name"]
            args = call["function"].get("arguments") or {}
            if isinstance(args, str):
                args = json.loads(args or "{}")
            if name in store.WRITES and not approve_writes:
                result = {"error": f"{name} needs a person's approval; it did not run"}
            elif name not in store.FUNCTIONS or name not in {t["function"]["name"] for t in tools}:
                result = {"error": f"there is no tool called {name}"}
            else:
                try:
                    result = store.FUNCTIONS[name](**args)
                except Exception as e:  # a bad argument goes back to the model as a result
                    result = {"error": str(e)}
            step.append((name, args, result))
            messages.append({"role": "tool", "content": json.dumps(result)})
    if max_steps:
        trace.append(("code", f"max_steps={max_steps} reached", "hand off"))
        return HANDOFF
    trace.append(("code", f"lab cap: stopped after {LAB_CAP} model calls", None))
    return None
