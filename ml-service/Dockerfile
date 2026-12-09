# ── Anantam ML service — lite image ───────────────────────────────────────────
# Powers the live web app's prediction boundary (ADMET_SERVICE_URL):
#   /predict/solubility, /predict/admet, /library/build, /leadopt/delivery, /health
# RDKit is a wheel, so this builds in ~1 min with no system compilers.
# The heavy docking endpoints (/screen/*) are NOT in this image — they return 503
# with a clear message. For those, build Dockerfile.full instead.
FROM python:3.12-slim

# Keep Python lean and unbuffered for container logs.
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# Install dependencies first for layer caching.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# App code (the docking stack is imported lazily, so its absence is fine here).
COPY main.py .
COPY pipeline ./pipeline

# Hosts (Render/Fly/Cloud Run/HF Spaces) inject $PORT; default to 8000 locally.
ENV PORT=8000
EXPOSE 8000

# Shell form so ${PORT} expands at runtime.
CMD uvicorn main:app --host 0.0.0.0 --port ${PORT}
