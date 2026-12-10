FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
# Python stops cleanly on Ctrl+C (SIGINT); as PID 1 it ignores Docker's default SIGTERM for 10 s
STOPSIGNAL SIGINT
CMD ["python", "app.py"]
