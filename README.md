Group_10
===============

COSC345-Software enginnering group 10 project repository

### Setup:

1. (optional) Setup Python Virtual Environment for project
```
conda create --name cosc345_proj python=3.13
conda activate cosc345_proj
```
2. Install dependencies
```
pip install "fastapi[standard]"
pip install ultralytics # provides yolo
```

### How to run:
Start the server:
```
fastapi dev main.py
```

Send a file to the API (use a separate terminal window or program):
```
curl -X POST "http://127.0.0.1:8000/upload-image/"   -H "accept: application/json"   -H "Content-Type: multipart/form-data"   -F "file=@uploads/test_img.png"
```