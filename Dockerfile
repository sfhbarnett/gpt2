FROM python:3.12-slim

WORKDIR /opt/ml/processing

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY fineweb.py .
