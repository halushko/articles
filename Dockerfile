FROM python:3.12-alpine@sha256:c5ba3deef00c7758561a0f03c26f44f10589263d40e732b8748e0d1f38f6dd89
WORKDIR /app
COPY portal/*.py ./
COPY contracts/contracts.py signing/signing.py billing/billing.py ./
COPY version.json ./version.json
COPY documentation/runtime/openapi-v0.json ./openapi-v0.json
COPY documentation/documentation.json ./documentation/documentation.json
COPY documentation/corpus/ ./documentation/corpus/
COPY portal/static/ ./static/
RUN mkdir /data && chown 10001:10001 /data
USER 10001:10001
ENV HOST=0.0.0.0 DATABASE=/data/scopus.sqlite PYTHONUNBUFFERED=1
CMD ["python", "app.py"]

