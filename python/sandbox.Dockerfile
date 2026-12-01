# Production sandbox for generated code: no network, read-only, non-root, resource-limited.
# docker build -f sandbox.Dockerfile -t agent-sandbox .
# docker run --rm --network none --read-only --memory 512m --cpus 1 --pids-limit 64 \
#   -v "$PWD/work:/work:ro" agent-sandbox
FROM python:3.15-slim
RUN useradd --create-home --uid 10001 sandbox
USER sandbox
WORKDIR /work
ENTRYPOINT ["python", "-I", "runner.py"]
