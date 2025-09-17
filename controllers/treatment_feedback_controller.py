from fastapi import APIRouter, Form, Request
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.templating import Jinja2Templates
from models.treatment_feedback_ai_model import generate_treatment_feedback
import markdown
import tempfile
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, ListFlowable, ListItem
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors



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
    # Create a temp PDF file
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".pdf")
    pdf_path = temp_file.name
    temp_file.close()

    # Setup PDF document
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=A4,
        rightMargin=50, leftMargin=50,
        topMargin=50, bottomMargin=50
    )

    # Styles
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="SectionHeading", fontSize=14, leading=18, spaceAfter=12, textColor=colors.darkblue))
    styles.add(ParagraphStyle(name="SubHeading", fontSize=12, leading=16, spaceAfter=8, textColor=colors.darkred))
    styles.add(ParagraphStyle(name="CustomBodyText", fontSize=11, leading=16, spaceAfter=6))
    
    story = []

    # Title
    story.append(Paragraph("X-ray Feedback Report", styles["Title"]))
    story.append(Spacer(1, 20))

    # # Description
    # story.append(Paragraph("Description", styles["SectionHeading"]))
    # story.append(Paragraph(description, styles["CustomBodyText"]))
    # story.append(Spacer(1, 15))

    # Feedback Section
    story.append(Paragraph("AI Feedback", styles["SectionHeading"]))

    # Split feedback into lines
    feedback_lines = result.split("\n")
    bullets = []
    for line in feedback_lines:
        line = line.strip()

        if not line:
            continue

        # Headings (Roman numerals or major sections)
        if line[0].isdigit() and line[1] == "." or line.startswith(("I.", "II.", "III.", "IV.", "V.")):
            story.append(Spacer(1, 10))
            story.append(Paragraph(line, styles["SubHeading"]))
        # Subtopics like "Pain Management:" etc.
        elif line.endswith(":"):
            story.append(Paragraph(line, styles["CustomBodyText"]))
        # Bullet point candidates
        elif line.startswith(("-", "•", "*")) or line[0].isdigit():
            clean_line = line.lstrip("-•*0123456789. ").strip()
            bullets.append(ListItem(Paragraph(clean_line, styles["CustomBodyText"])))
        else:
            # Normal paragraph text
            story.append(Paragraph(line, styles["CustomBodyText"]))

    # Add bullets if we collected any
    if bullets:
        story.append(ListFlowable(bullets, bulletType="bullet", leftIndent=20))

    # Build PDF
    doc.build(story)

    return FileResponse(pdf_path, filename="xray_feedback.pdf", media_type="application/pdf")