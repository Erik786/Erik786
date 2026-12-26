FROM python:3.12-slim
WORKDIR /work
COPY verify.py ./
COPY canary/*.py ./canary/
COPY evals/*.py evals/*.json ./evals/
COPY outbox/*.py ./outbox/
COPY retrieval/*.py retrieval/*.json ./retrieval/
COPY agent-lab/*.py agent-lab/scores.json ./agent-lab/
COPY agent-lab/data/*.json ./agent-lab/data/
USER 65534:65534
CMD ["python3", "-B", "verify.py"]
