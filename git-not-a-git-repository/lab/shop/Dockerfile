FROM python:3.12-alpine
RUN apk add --no-cache git
WORKDIR /app
COPY . .
RUN git rev-parse --short HEAD > version.txt
CMD ["python", "app.py"]
