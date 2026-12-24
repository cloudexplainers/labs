import os
from flask import Flask, Response, render_template, request
from openai import APIStatusError, OpenAI

app = Flask(__name__)
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.environ["OPENROUTER_API_KEY"],
    max_retries=0,
)
BACKUP = "nvidia/nemotron-3.5-lightning:free"
MODELS = open("models.txt").read().split()


@app.get("/")
def home():
    return render_template("index.html", models=MODELS)


@app.get("/draw")
def draw():
    prompt = f"Draw {request.args['what']} as an SVG image. Reply with only the SVG code."
    stream = client.chat.completions.create(
        model=request.args["model"],
        messages=[{"role": "user", "content": prompt}],
        stream=True,
        extra_body={"models": [BACKUP]},
    )
    return Response(words(stream), mimetype="text/plain")


def words(stream):
    for n, chunk in enumerate(stream):
        if n == 0:
            yield f"<!-- {chunk.model} -->"
        if chunk.choices and chunk.choices[0].delta.content:
            yield chunk.choices[0].delta.content


@app.errorhandler(APIStatusError)
def refused(error):
    return error.message, error.status_code


app.run(port=8000, threaded=True)
