# P199's laptop: the official Python 3.15 image (Debian), with ruff (the linter the video runs) and pyte (a terminal
# screen emulator: it draws the >>> prompt exactly as a terminal shows it, for the capture; not shown in the video).
FROM python:3.15-slim
RUN pip install --no-cache-dir --root-user-action=ignore ruff==0.17.6 pyte \
 && useradd -m -s /bin/bash dev && mkdir -p /home/dev/receipt && chown dev:dev /home/dev/receipt
COPY steps /srv/steps
COPY repl.py /srv/repl.py
