# The laptop: Python, plus gguf and tiktoken so the app can count tokens with Llama 3.2's own vocabulary.
# The model runs in a second container, the official ollama/ollama image (http://ollama:11434); its model files are
# mounted here read-only, so the count uses the same file the server runs.
FROM python:3.13-slim
RUN pip install --no-cache-dir "gguf==0.19.0" "tiktoken==0.14.0"
RUN useradd -m -s /bin/bash dev && mkdir /models \
 && ln -s /ollama/models/blobs/sha256-dde5aa3fc5ffc17176b5e8bdc82f587b24b2678c6c66101bf7da77af9f7ccdff /models/llama3.2-3b.gguf
COPY --chown=dev chat.py tokens.py bench.py pieces.py tools.json talk.txt rules.txt handoff.txt /home/dev/app/
ENV OLLAMA_URL=http://ollama:11434 PYTHONDONTWRITEBYTECODE=1
USER dev
WORKDIR /home/dev/app
