Group_10
===============
COSC345-Software enginnering group 10 project repository

### Status:
[![pipeline status](https://altitude.otago.ac.nz/lyaan760/cosc345-group10-ci/badges/main/pipeline.svg)](https://altitude.otago.ac.nz/lyaan760/cosc345-group10-ci/-/commits/main)

## Install / run

### Setup:

1. (optional) Setup Python Virtual Environment for project for managing dependencies:
```bash
conda create --name cosc345_proj python=3.13
conda activate cosc345_proj
```
2. Install dependencies:
```bash
pip install "fastapi[standard]" # for web server
pip install ultralytics # provides yolo AI
pip install jinja2 # templating engine to make webpages dynamic
pip install SQLAlchemy # for sql in python
pip install psycopg2 # for interacting with postgresSQL with python
pip install python-dotenv # for enviroment file
pip install bcrypt # for encrypting passwords
pip install itsdangerous # for storing user in session
pip install requests # for ai api
pip install markdown
pip install reportlab
```

3. Set up an enviroment file:
```
DB_CONNECTION=replace with database
DB_HOST=replace with database url
DB_PORT=replace with database port
DB_DATABASE=replace with database name
DB_USERNAME=replace with your user name
DB_PASSWORD=replace with your password
DB_SCHEMA=replace with the schema
SECRET_KEY=replace with a secret key
```

### How to run:
Start the server:
```bash
fastapi dev main.py
```

The home page should be available at [http://127.0.0.1:8000/](http://127.0.0.1:8000/).

To test the AI image detector, send a post request with image file to [http://127.0.0.1:8000/upload-image](http://127.0.0.1:8000/upload-image). You can do that with this command (the AI should detect a "humerus fracture" with the test image I've provided):
```
curl -X POST "http://127.0.0.1:8000/upload-image/"   -H "accept: application/json"   -H "Content-Type: multipart/form-data"   -F "file=@uploads/test_img.png"
```

## Project Structure
```text
Xray_AI_Project/
│
├── controllers/ # API and page routing
├── models/ # database models and AI models
├── views/ # HTML templates (extend 'base.html')
├── static/ # Static assets (CSS, JS, images)
├── uploads/ # Uploaded images dir - we might want to change this?
├── main.py # Main application entrypoint
└── README.md # Project documentation
```