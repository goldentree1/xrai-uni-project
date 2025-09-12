import os
import shutil
import json
from fastapi import APIRouter, File, UploadFile, HTTPException, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from models.yolo_model import model

router = APIRouter()

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

templates = Jinja2Templates(directory="templates")


@router.get("/xray", response_class=HTMLResponse)
async def xray_page(request: Request):
    """
    Render the doctor-facing X-ray upload page.
    """
    return templates.TemplateResponse("xray.html", {"request": request})


@router.post("/upload-image/")
async def upload_image(file: UploadFile = File(...), notes: str = Form("")):
    """
    Save an uploaded X-ray image and run YOLO inference.
    """
    filename = os.path.basename(file.filename)
    file_path = os.path.join(UPLOAD_DIR, filename)

    # Save uploaded file
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        # Run YOLO model
        results = model(file_path)

        payload = []
        for r in results:
            payload.append({
                "speed": r.speed,
                "predictions": json.loads(r.to_json())
            })

        return {
            "file": filename,
            "notes": notes,
            "results": payload
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Inference failed: {e}")
