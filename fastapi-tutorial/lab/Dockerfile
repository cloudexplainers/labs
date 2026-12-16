# The FastAPI tutorial's laptop: the official python:3.14-slim image (Debian) with curl, and one user, dev.
# Nothing from PyPI is preinstalled: the demo creates the virtual environment and runs pip on camera.
# The app's versions wait in ~/steps and are copied into ~/inventory-api/main.py off camera, one step at a time.
FROM python:3.14-slim
RUN apt-get update && apt-get install -y --no-install-recommends curl procps \
 && rm -rf /var/lib/apt/lists/* \
 && useradd -m -s /bin/bash dev
USER dev
RUN mkdir -p /home/dev/inventory-api /home/dev/steps
COPY --chown=dev:dev steps/ /home/dev/steps/
COPY --chown=dev:dev two-requests.sh /home/dev/inventory-api/two-requests.sh
WORKDIR /home/dev/inventory-api
CMD ["sleep", "infinity"]
