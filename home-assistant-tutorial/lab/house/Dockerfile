FROM python:3.13-alpine
RUN pip install --no-cache-dir paho-mqtt==2.1.0
WORKDIR /app
COPY house.py index.html house.js ./
EXPOSE 8080
CMD ["python", "-u", "house.py"]
