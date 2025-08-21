from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from controllers import homepage_controller, xrai_controller, loginpage_controller, signup_page_controller

app = FastAPI()

# Load static files like CSS, images, etc.
app.mount("/static", StaticFiles(directory="static"), name="static")

# Routes
app.include_router(homepage_controller.router)
app.include_router(xrai_controller.router)
app.include_router(loginpage_controller.router)
app.include_router(signup_page_controller.router)
