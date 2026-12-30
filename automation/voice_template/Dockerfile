FROM python:3.13-slim-bookworm
WORKDIR /app
RUN useradd --create-home --uid 10001 worker
COPY requirements.txt .
RUN --mount=type=secret,id=build_ca,target=/run/secrets/build-ca.pem,mode=0444 \
    if [ -f /run/secrets/build-ca.pem ]; then export PIP_CERT=/run/secrets/build-ca.pem; fi && \
    python -m pip install --no-cache-dir -r requirements.txt && python -m pip check
COPY --chown=worker:worker agent.py profile.json ./
USER worker
RUN --mount=type=secret,id=build_ca,target=/run/secrets/build-ca.pem,mode=0444 \
    if [ -f /run/secrets/build-ca.pem ]; then export SSL_CERT_FILE=/run/secrets/build-ca.pem REQUESTS_CA_BUNDLE=/run/secrets/build-ca.pem; fi && \
    python agent.py download-files
CMD ["python", "agent.py", "start"]
