FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && playwright install --with-deps chromium

COPY . .
ENV PYTHONUNBUFFERED=1
# default: whole suite in parallel; override the command to run a subset, e.g. `-m smoke`
ENTRYPOINT ["pytest", "-n", "4"]
