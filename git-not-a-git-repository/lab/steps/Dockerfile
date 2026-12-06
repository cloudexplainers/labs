FROM python:3.12-alpine
ARG COMMIT=unknown
WORKDIR /app
COPY . .
RUN echo "$COMMIT" > version.txt
CMD ["python", "app.py"]
