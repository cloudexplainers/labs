# Your app's image, myapp: Flask and the Redis client, plus iproute2 so `ip` and `ss` can show its network.
FROM python:3.13-alpine
RUN apk add --no-cache iproute2 && pip install --no-cache-dir flask==3.1.3 redis==8.2.0
WORKDIR /app
COPY app.py .
CMD ["flask", "run", "--host=0.0.0.0"]
