# TaskFlow runtime image.
# Build from this directory:
#   docker build -t taskflow:local app
# The image contains the application only. Tests stay on the host and in Jenkins workspaces.

FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/opt/taskflow

RUN useradd --create-home --uid 10001 --shell /usr/sbin/nologin taskflow

WORKDIR /opt/taskflow

COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt \
    && rm /tmp/requirements.txt

COPY __init__.py main.py /opt/taskflow/app/

USER taskflow
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')"]

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
