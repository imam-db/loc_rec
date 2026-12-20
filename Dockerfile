# Image API v2 untuk Cloudflare Containers (ADR 0010, spec §5.12).
# Dibangun dari akar repo: berisi api/, modul skor pipeline, dan snapshot data yang di-commit.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app

COPY api/requirements.txt api/requirements.txt
RUN pip install -r api/requirements.txt

COPY pipeline/__init__.py pipeline/config.py pipeline/scoring.py pipeline/
COPY api/ api/
COPY snapshots/ snapshots/

# Container berada di belakang Worker, yang meneruskan IP pengunjung lewat X-Forwarded-For.
ENV SNAPSHOT_DIR=/app/snapshots TRUST_PROXY=true CORS_ORIGINS="" RATE_LIMIT_PER_MINUTE=60
EXPOSE 8000
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers", "--forwarded-allow-ips", "*"]
