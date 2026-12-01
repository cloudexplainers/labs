# P185's lab: the help center search of a small online shop's app. Stock python:3.12-slim with three pinned PyPI
# packages (psycopg to talk to Postgres, numpy for the 2-D map, Hugging Face's tokenizers to show the word pieces) and
# nomic-embed-text v1.5's own tokenizer file from its model page (pinned revision). The embedding and reading models
# run in a second container, the official ollama/ollama image (http://ollama:11434); the vectors live in a third, the
# official pgvector/pgvector image (Postgres 17 + pgvector), reached as "db".
FROM python:3.12-slim
RUN pip install --no-cache-dir "psycopg[binary]==3.3.9" "tokenizers==0.23.3" "numpy==2.5.5" \
 && python3 -c "import urllib.request, os; os.makedirs('/usr/local/share/nomic'); urllib.request.urlretrieve('https://huggingface.co/nomic-ai/nomic-embed-text-v1.5/resolve/e9b6763023c676ca8431644204f50c2b100d9aab/tokenizer.json', '/usr/local/share/nomic/tokenizer.json')"
RUN useradd -m -s /bin/bash dev
COPY --chown=dev articles /home/dev/help/articles
COPY help.py /usr/local/lib/help.py
RUN for n in tokens embed similar index search rerank map; do ln -s /usr/local/lib/help.py /usr/local/bin/$n; done \
 && chmod 755 /usr/local/lib/help.py
ENV OLLAMA_URL=http://ollama:11434 DATABASE_URL=postgresql://postgres@db/help
WORKDIR /home/dev/help
