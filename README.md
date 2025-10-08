Group_10
===============
COSC345-Software enginnering group 10 project repository

### Status:
[![pipeline status](https://altitude.otago.ac.nz/lyaan760/cosc345-group10-ci/badges/main/pipeline.svg)](https://altitude.otago.ac.nz/lyaan760/cosc345-group10-ci/-/commits/main)

## Install / run locally

### Setup:

Make sure Python is installed first (version >= 3.12). 

1. (optional) Setup Python Virtual Environment for project for managing dependencies:
```bash
conda create --name cosc345_proj python=3.13
conda activate cosc345_proj
```
2. Install dependencies:
```bash
bash setup.sh
# if you install new dependencies, add them to setup.sh please :-)
```

3. Set up an enviroment file with following contents:
```
DB_CONNECTION=replace with database
DB_HOST=replace with database url
DB_PORT=replace with database port
DB_DATABASE=replace with database name
DB_USERNAME=replace with your user name
DB_PASSWORD=replace with your password
DB_SCHEMA=replace with the schema
SECRET_KEY=replace with a secret key (32-bit randomly generated string)
GEMINI_API_KEY=replace with google gemini api key (for ai chatbot only)
SENDGRID_API_KEY=replace with sendgrid api key (for xrai password recovery only)
```

Put this in '.env' file in the root of project.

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

## Deployment

Our deployment uses a virtual machine on Google Cloud Platform's Compute Engine, and as such, the
deployment will likely be difficult to replicate easily.

#### IMPORTANT
Otago's firewall blocks our [deployed website](https://xrai.me)!
This means you will need to test the deployment **outside** of Otago's network (and use Gmail address if testing out password recovery feature, which sends an email from our domain).

The scripts used on the deployed server are in [_gcp_scripts](./_gcp_scripts/) if you are interested. 
Wireguard VPN was setup for Otago Postgres access, service files keep the app running, and we have the domain [xrai.me](https://xrai.me/) pointing to the VM's IP address with SSL fully-configured (with HTTP redirects).

This SSH command was used to update the deployment:
```bash
# SSH_KEY must be in /home/gitlabci/.ssh/authorized_keys on GCP
# REPO_URL is your URL to clone the project from GitBucket
ssh -i "$SSH_KEY" gitlabci@35.189.26.151 \
"sudo REPO_URL='$REPO_URL' /opt/XRAI/clone_xrai.sh"
```

## Project Structure
```text
Xray_AI_Project/
│
├── AI/ # Trained YOLO model artefacts for X-ray object detection
├── controllers/ # API and page routing
├── controllers/ # API and page routing
├── models/ # database models and AI models
├── views/ # HTML templates (extend 'base.html')
├── static/ # Static assets (CSS, JS, images)
├── uploads/ # Uploaded images dir - we might want to change this?
├── main.py # Main application entrypoint
└── README.md # Project documentation
```

