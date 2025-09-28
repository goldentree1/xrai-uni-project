from fastapi import FastAPI, Request
from starlette.middleware.sessions import SessionMiddleware
from starlette.exceptions import HTTPException as StarletteHTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.templating import Jinja2Templates

import os
from dotenv import load_dotenv

# Import controllers and routers
from controllers import (
    homepage_controller,
    xrai_controller,
    loginpage_controller,
    signup_page_controller,
    profile_controller,
    treatment_feedback_controller,
    myreports_controller,
    messages_controller
)
from routes.user_routes import router as user_router

load_dotenv()

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")

# Serve favicon from /static
@app.get("/favicon.ico", include_in_schema=False)
async def favicon():
    return FileResponse(os.path.join("static", "favicon.ico"))

app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("SECRET_KEY", "supersecret"),
    session_cookie="session_id",
    max_age=60 * 60,  # 1 hour
    same_site="lax",
    https_only=False,
)

app.include_router(homepage_controller.router)
app.include_router(xrai_controller.router)
app.include_router(loginpage_controller.router)
app.include_router(signup_page_controller.router)
app.include_router(profile_controller.router)
app.include_router(treatment_feedback_controller.router)
app.include_router(myreports_controller.router)
app.include_router(messages_controller.router)
app.include_router(user_router)

templates = Jinja2Templates(directory="views/templates")

@app.exception_handler(StarletteHTTPException)
async def custom_http_exception_handler(request: Request, exc: StarletteHTTPException):
    if exc.status_code == 404:
        return templates.TemplateResponse(
            "404.html",
            {"request": request},
            status_code=404
        )
    return HTMLResponse(str(exc.detail), status_code=exc.status_code)

@app.exception_handler(StarletteHTTPException)
async def custom_http_exception_handler(request: Request, exc: StarletteHTTPException):
    if exc.status_code == 403:
        return templates.TemplateResponse(
            "403.html",
            {"request": request},
            status_code=403
        )
    return HTMLResponse(str(exc.detail), status_code=exc.status_code)
