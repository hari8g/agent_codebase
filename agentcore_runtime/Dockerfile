# Build from repository root:
#   docker build -f agentcore_runtime/Dockerfile .
FROM python:3.11-slim
WORKDIR /opt/agent
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . /opt/agent/repo
WORKDIR /opt/agent/repo
ENV PYTHONPATH=/opt/agent/repo
CMD ["python", "-m", "agentcore_runtime.agent"]
