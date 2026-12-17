FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
# libatomic1 is required by the Playwright driver (node) and is missing in the slim image
RUN apt-get update && apt-get install -y --no-install-recommends libatomic1 \
    && rm -rf /var/lib/apt/lists/* \
    && pip install --no-cache-dir -r requirements.txt \
    && playwright install --with-deps chromium

COPY . .
ENV PYTHONUNBUFFERED=1
# default: whole suite in parallel; override the command to run a subset, e.g. `-m smoke`
ENTRYPOINT ["pytest", "-n", "4"]
