from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

router = APIRouter()

templates = Jinja2Templates(directory="views/templates")

@router.get("/user-guide", response_class=HTMLResponse)
async def user_guide(request: Request):
    """
    Controller: Renders the user guide HTML page.

    URL: /user-guide
    Method: GET
    """
    return templates.TemplateResponse("user_guide.html", {"request": request})
