# Build Python dependencies separately from the runtime image.
FROM python:3.11-slim AS builder
WORKDIR /build
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# Minimal runtime, running as an unprivileged user.
FROM python:3.11-slim AS runtime
RUN groupadd --system agent && useradd --system --gid agent --home-dir /app agent
WORKDIR /app
COPY --from=builder /install/ /usr/local/
COPY app/ ./app/
COPY utils/ ./utils/
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
USER agent
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD python -c "import os,urllib.request; urllib.request.urlopen('http://127.0.0.1:%s/health' % os.getenv('PORT','8000'))"
CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 2"]
