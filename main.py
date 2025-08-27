from fastapi import FastAPI
from starlette.middleware.sessions import SessionMiddleware
import os
from dotenv import load_dotenv

from fastapi.staticfiles import StaticFiles
from controllers import homepage_controller, xrai_controller, loginpage_controller, signup_page_controller, profile_controller

from routes.user_routes import router as user_router

app = FastAPI()

# Load static files like CSS, images, etc.
app.mount("/static", StaticFiles(directory="static"), name="static")

app.add_middleware(SessionMiddleware, secret_key=os.getenv("SECRET_KEY"), session_cookie="session_id", max_age=60 * 60, same_site="lax", https_only=False )

# Routes
app.include_router(homepage_controller.router)
app.include_router(xrai_controller.router)
app.include_router(loginpage_controller.router)
app.include_router(signup_page_controller.router)
app.include_router(profile_controller.router)

app.include_router(user_router)
