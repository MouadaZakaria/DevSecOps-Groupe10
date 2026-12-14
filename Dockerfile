FROM python:3.11-alpine

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# 1. Hardening: Create non-root user and group
RUN addgroup -S appgroup && adduser -S appuser -G appgroup

# 2. Install Flask BEFORE removing packaging tools, then remove setuptools/wheel (eliminates HIGH CVEs)
RUN pip install --no-cache-dir flask && \
    pip uninstall -y setuptools wheel && \
    rm -rf /usr/local/lib/python3.11/site-packages/setuptools* \
           /usr/local/lib/python3.11/site-packages/wheel*

# 3. Copy the patched application and grant ownership to appuser
COPY app.py .
RUN chown -R appuser:appgroup /app

# 4. Hardening: Switch execution to non-privileged user
USER appuser

EXPOSE 5000

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import socket; s=socket.create_connection(('127.0.0.1', 5000), 2); s.close()" || exit 1

CMD ["flask", "--app", "app", "run", "--host=0.0.0.0", "--port=5000"]
