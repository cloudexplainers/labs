# P213's lab: a laptop with Python and two real tokenizers. Stock python:3.12-slim with two pinned PyPI packages:
# gguf (reads the model file Ollama runs, where Llama 3.2's vocabulary is stored) and tiktoken (OpenAI's tokenizer
# library, with its o200k_base vocabulary for GPT-4o downloaded at build time). The model itself runs in a second
# container, the official ollama/ollama image (http://ollama:11434). Its model files are mounted read-only at /ollama,
# so the tokenizer reads the same llama3.2:3b file the server runs.
FROM python:3.12-slim
ENV TIKTOKEN_CACHE_DIR=/usr/local/share/tiktoken
RUN pip install --no-cache-dir "gguf==0.19.0" "tiktoken==0.14.0" \
 && python3 -c "import tiktoken; tiktoken.get_encoding('o200k_base')"
RUN useradd -m -s /bin/bash dev && mkdir /models \
 && ln -s /ollama/models/blobs/sha256-dde5aa3fc5ffc17176b5e8bdc82f587b24b2678c6c66101bf7da77af9f7ccdff /models/llama3.2-3b.gguf
COPY --chown=dev docs /home/dev/docs
# long.txt: one short note, then the backup guide four times over (about 5,200 tokens: more than Ollama's default window)
RUN cd /home/dev/docs && (echo "Before you start: the label on the backup drive says BLUE-7."; echo; cat backups.txt backups.txt backups.txt backups.txt) > long.txt && chown dev:dev long.txt
COPY tok.py /usr/local/lib/tok.py
RUN for n in tokens vocab count languages train ask; do ln -s /usr/local/lib/tok.py /usr/local/bin/$n; done \
 && chmod 755 /usr/local/lib/tok.py
ENV OLLAMA_URL=http://ollama:11434
WORKDIR /home/dev/docs
