# Small, production-ready image for the Flask demo.
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# Install deps first so this layer caches across code changes.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Cloud Run sets $PORT (defaults to 8080); gunicorn must bind to it.
ENV PORT=8080
EXPOSE 8080

# 2 workers x 4 threads is plenty for a demo; timeout 0 lets Cloud Run manage it.
CMD exec gunicorn --bind :$PORT --workers 2 --threads 4 --timeout 0 app:app
