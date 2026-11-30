#!/bin/bash

# Navigate to this script's directory
cd "$(dirname "$0")"

# Activate the project virtual environment
source /home/sense-env/bin/activate

# Start FastAPI dashboard
python -m uvicorn server:app --host 0.0.0.0 --port 8000
