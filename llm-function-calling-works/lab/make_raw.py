"""Builds app/raw.json at image build: the same request as request.json, written out as the one block of text the
model reads, following llama3.2:3b's prompt template (ollama show llama3.2:3b --template): the system lines, the
tool-calling instruction, each tool as one line of JSON, then the question. demo_driver.py checks that Ollama counts
exactly as many tokens in it as in the /v1/chat/completions request (raw: true sends the text as it is)."""
import json

req = json.load(open("app/request.json"))
system, question = (m["content"] for m in req["messages"])


def tool_line(t):   # as Ollama writes a tool into the template: compact JSON, "required" before "properties"
    f = t["function"]
    p = f["parameters"]
    params = {"type": p["type"], "required": p["required"], "properties": p["properties"]}
    return json.dumps({"type": t["type"], "function": {"name": f["name"], "description": f["description"],
                                                        "parameters": params}}, separators=(",", ":"))


prompt = ("<|start_header_id|>system<|end_header_id|>\n\nCutting Knowledge Date: December 2023\n\n" + system
          + "When you receive a tool call response, use the output to format an answer to the orginal user question."
          "\n\nYou are a helpful assistant with tool calling capabilities.<|eot_id|>"
          "<|start_header_id|>user<|end_header_id|>\n\nGiven the following functions, please respond with a JSON for a "
          "function call with its proper arguments that best answers the given prompt.\n\n"
          'Respond in the format {"name": function name, "parameters": dictionary of argument name and its value}. '
          "Do not use variables.\n\n"
          + "".join(tool_line(t) + "\n" for t in req["tools"]) + "\n" + question
          + "<|eot_id|><|start_header_id|>assistant<|end_header_id|>\n\n")
raw = {"model": req["model"], "prompt": prompt, "raw": True, "stream": False,
       "options": {"temperature": req["temperature"], "seed": req["seed"]}}
open("app/raw.json", "w").write(json.dumps(raw, indent=2) + "\n")
