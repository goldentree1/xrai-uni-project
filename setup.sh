#!/bin/bash

echo "Starting package installation..."

# Install standard packages
pip install fastapi[standard]
pip install jinja2
pip install SQLAlchemy
pip install python-dotenv
pip install bcrypt
pip install itsdangerous
pip install psycopg2-binary
pip install requests
pip install opencv-python
pip install ultralytics --no-deps
pip install numpy
pip install markdown
pip install reportlab
pip install sendgrid

# Install PyTorch for CPU
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu

pip install polars # i seemed to need this on GCP?

echo "All packages installed successfully!"
