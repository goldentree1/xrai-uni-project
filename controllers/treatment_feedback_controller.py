from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from models.treatment_feedback_ai_model import generate_treatment_feedback
import markdown   # <-- add this

router = APIRouter()
templates = Jinja2Templates(directory="views/templates")

@router.get("/feedback", response_class=HTMLResponse)
async def feedback_form(request: Request):
    return templates.TemplateResponse("treatmentFeedback.html", {"request": request, "result": None})

@router.post("/feedback", response_class=HTMLResponse)
async def feedback_submit(request: Request, description: str = Form(...)):
    ai_feedback = generate_treatment_feedback(description)  # raw text from AI
    html_output = markdown.markdown(ai_feedback)            # convert to HTML
    return templates.TemplateResponse(
        "treatmentFeedback.html",
        {"request": request, "result": html_output}
    )
