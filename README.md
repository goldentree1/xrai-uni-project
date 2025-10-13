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

## Technical Documentation

### Overview
XRAI is a web-based Python application that allows patients and doctors to upload X-ray images, have them analyzed by AI to detect issues such as fractures, and receive LLM-generated feedback on the injuries.

### Project Structure
```text
Xray_AI_Project/
│
├── AI/ # Trained AI model artefacts
├── controllers/ # API and page routing
├── database/ # SQL for database setup
├── models/ # database and AI models
├── views/ # HTML templates and components
├── static/ # Static assets (e.g., JS, CSS, images)
├── uploads/ # Uploaded images directory
│
├── main.py # Main application entrypoint
└── README.md # Project documentation
```

The project is based on Models-Views-Controllers (MVC) architecture where:
- [**Models**](./models/) hold database and AI models, providing data structures used in the project. Models provide reliable data structures that mimic the database and can be used throughout the codebase. They use the [SQLAlchemy Python library](https://www.sqlalchemy.org/) as an ORM to make this simple.
- [**Views**](./views/) contains the frontend HTML pages and Javascript that are served to the user. Each view extends [base.html](./views/templates/base.html) for the basic HTML structure and uses the [Jinja2 Templating Engine](https://jinja.palletsprojects.com/en/stable/intro/) and Javascript for dynamic content.
- [**Controllers**](./controllers/) contains the backend logic required for the various endpoints and functionalities (e.g., the X-Ray image upload, logic to call AI models, user login, etc.). Controllers use [FastAPI](https://fastapi.tiangolo.com/), [Jinja2](https://jinja.palletsprojects.com/en/stable/intro/) and [SQLAlchemy](https://www.sqlalchemy.org/) to serve database-populated views to users and other backend routes that users only interact with indirectly through the frontend. 

In addition to basic MVC directories, there are other directories with more specialised functionality:
- [**AI**](./AI) for the trained [YOLO AI](https://github.com/ultralytics/ultralytics) model (and its artefacts) that is used for X-Ray image detection (e.g., detecting a 'humerus fracture' with a certain confidence level). The [main script](./AI/main.py) is used to retrain the AI with additional labelled x-ray image datasets.
- [**database**](./database/) for SQL scripts and ERDs. This allows setting up a new database for the project ([see setup.sql](./database/setup.sql)), populating it ([see data.sql](./database/data.sql)) and setting access permissions (specific to COSC345 Postgres database setup, [see access.sql](./database/access.sql)).
- [**static**](./static/) directory for static files such as images, CSS and Javascript. These are served by the application under /static/.
- [**uploads**](./uploads/) for images uploaded by users.
- [**utils**](./utils/) for utilities that may be used in multiple parts of the codebase such as checking cookies for the user session.

The [**main.py**](./main.py) Python script provides an entrypoint for the application. It includes all the routers from controllers and serves content. It is run in development with:
```bash
fastapi dev main.py
```

### Detailed Documentation
Detailed documentation can be viewed by running the above command and visiting [127.0.0.1:8000/docs#](http://127.0.0.1:8000/docs#). This page contains all available routes and schemas in the project.
