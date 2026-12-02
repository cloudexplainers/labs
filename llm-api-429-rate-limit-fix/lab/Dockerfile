# Your laptop for P190: a stock Ubuntu 24.04 with curl, jq and Python, plus requests and the official OpenAI SDK
# in a virtual environment that is first on PATH. No key is baked in: demo.sh passes them at run time.
FROM ubuntu:24.04
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
      curl jq ca-certificates python3 python3-venv && rm -rf /var/lib/apt/lists/*
RUN useradd -m -s /bin/bash dev
USER dev
RUN python3 -m venv /home/dev/.venv && /home/dev/.venv/bin/pip install -q requests==2.32.5 openai
ENV PATH=/home/dev/.venv/bin:$PATH
COPY --chown=dev:dev app /home/dev/app
WORKDIR /home/dev/app
