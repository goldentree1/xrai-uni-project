from fastapi import APIRouter, Form, Request
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from models.treatment_feedback_ai_model import generate_treatment_feedback
import markdown   # <-- add this
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.pdfgen import canvas
import tempfile
import os
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4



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

@router.post("/download_pdf")
async def download_pdf(description: str = Form(...), result: str = Form(...)):
    # Create a temporary file
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
    pdf_path = temp_file.name
    temp_file.close()

    # Setup PDF document
    doc = SimpleDocTemplate(pdf_path, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    # Title
    story.append(Paragraph("X-ray Feedback Report", styles["Title"]))
    story.append(Spacer(1, 20))

    # Description
    story.append(Paragraph("<b>Description:</b>", styles["Heading2"]))
    story.append(Paragraph(description, styles["Normal"]))
    story.append(Spacer(1, 12))

    # AI Feedback
    story.append(Paragraph("<b>AI Feedback:</b>", styles["Heading2"]))
    story.append(Paragraph(result.replace("\n", "<br/>"), styles["Normal"]))

    # Build PDF
    doc.build(story)

    return FileResponse(pdf_path, filename="xray_feedback.pdf", media_type="application/pdf")