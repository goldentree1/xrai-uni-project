#!/bin/bash

# this file lives on the GCP server at /opt/XRAI

set -e

cd /opt/XRAI/xrai_dir
source venv/bin/activate
exec uvicorn main:app --host 127.0.0.1 --port 8000 >> /opt/XRAI/fastapi.log 2>&1