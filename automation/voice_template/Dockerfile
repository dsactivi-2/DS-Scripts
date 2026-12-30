FROM python:3.13-slim-bookworm
WORKDIR /app
RUN useradd --create-home --uid 10001 worker
COPY requirements.txt .
RUN python -m pip install --no-cache-dir -r requirements.txt && python -m pip check
COPY --chown=worker:worker agent.py profile.json ./
USER worker
RUN python agent.py download-files
CMD ["python", "agent.py", "start"]
