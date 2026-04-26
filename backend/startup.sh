#!/bin/bash

# Azure App Service startup script for FastAPI application

echo "Starting application..."

# Install dependencies
pip install -r requirements.txt

# Initialize database (create tables if not exist)
python init_database.py

# Mark migrations as applied
alembic stamp head

# Start Gunicorn with Uvicorn workers
gunicorn app.main:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000 \
  --timeout 120 \
  --access-logfile - \
  --error-logfile -

