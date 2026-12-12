# The lab: your server, with a small Python app (ask = chat.py) that talks to a model in a second container
# (the official ollama/ollama image, http://ollama:11434, OpenAI-compatible /v1/chat/completions). No pip packages:
# only Python's standard library, plus curl and jq for the raw request.
FROM python:3.13-slim
RUN apt-get update && apt-get install -y --no-install-recommends curl jq && rm -rf /var/lib/apt/lists/*
RUN useradd -m -s /bin/bash dev
COPY --chown=dev app /home/dev/app
COPY make_raw.py /tmp/make_raw.py
RUN cd /home/dev && python3 /tmp/make_raw.py && chown dev:dev app/raw.json && rm /tmp/make_raw.py
RUN chmod 755 /home/dev/app/chat.py && ln -s /home/dev/app/chat.py /usr/local/bin/ask
WORKDIR /home/dev/app
