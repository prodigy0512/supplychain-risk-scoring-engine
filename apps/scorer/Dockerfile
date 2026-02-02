FROM python:3.11-slim
WORKDIR /app
COPY pyproject.toml /app/pyproject.toml
COPY setup.py /app/setup.py
COPY core /app/core
COPY apps /app/apps
COPY data /app/data
RUN pip install --no-cache-dir -U pip && pip install --no-cache-dir -e .
