import base64
import os
import shutil
import json
from datetime import datetime
from typing import List
from fastapi import APIRouter, Request, UploadFile, File, Form, Depends, HTTPException, Query
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy import or_
from database.db import get_db
from models.user_model import User
from models.upload_model import Upload, UploadAccess, XrayImage
from models.yolo_model import model
from utils.auth import get_current_user
from fastapi import Form


router = APIRouter()
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

templates = Jinja2Templates(directory="views/templates")


@router.get("/xray")
def xray_page(request: Request, current_user: User = Depends(get_current_user)):
    if not current_user or not current_user.doctor:
        raise HTTPException(status_code=403, detail="Only doctors can access X-ray uploads")

    return templates.TemplateResponse(
        "xray.html",
        {"request": request, "current_user": current_user, "title": "X-ray Upload"}
    )


@router.get("/search-patients")
def search_patients(
    q: str = Query(..., min_length=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not current_user or not current_user.doctor:
        raise HTTPException(status_code=403, detail="Only doctors can search patients")

    q_like = f"%{q}%"
    patients = db.query(User).filter(
        User.patient == True,
        or_(
            User.first_name.ilike(q_like),
            User.last_name.ilike(q_like)
        )
    ).limit(10).all()

    results = [
        {
            "user_id": p.user_id,
            "name": f"{p.first_name} {p.last_name}",
            "dob": p.date_of_birth.strftime("%Y-%m-%d") if p.date_of_birth else "N/A"
        }
        for p in patients
    ]
    return results

@router.post("/upload-image/")
def upload_image(
    files: List[UploadFile] = File(...),
    patient_id: int = Form(...),
    upload_notes: str = Form(""),
    image_notes: List[str] = Form([]),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not current_user or not current_user.doctor:
        raise HTTPException(status_code=403, detail="Only doctors can upload X-rays")

    try:
        # --- Create Upload record ---
        new_upload = Upload(
            upload_name=files[0].filename if files else "Unnamed Upload",
            upload_notes=upload_notes,
            upload_owner=current_user.user_id,
            upload_date=datetime.utcnow()
        )
        db.add(new_upload)
        db.commit()
        db.refresh(new_upload)

        # --- Give patient access ---
        patient_access = UploadAccess(
            upload_id=new_upload.upload_id,
            user_id=patient_id,
            permissions=1
        )
        db.add(patient_access)
        db.commit()

        results_summary = []

        # --- Process each file ---
        for idx, file in enumerate(files):
            filename = os.path.basename(file.filename)
            file_path = os.path.join(UPLOAD_DIR, filename)
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)

            note = image_notes[idx] if len(image_notes) > idx else ""

            # Run YOLO model
            model_results = model(file_path)  # returns a list of results

            # Convert image to base64 for frontend display
            with open(file_path, "rb") as img_f:
                image_base64 = base64.b64encode(img_f.read()).decode("utf-8")

            # --- save each YOLO prediction as XrayImage ---
            xray_record = XrayImage(
                upload_id=new_upload.upload_id,
                notes=note,
                prediction=json.dumps([r.to_json() for r in model_results]),
                image_data=open(file_path, "rb").read(),
                upload_date=datetime.utcnow()
            )
            db.add(xray_record)
            db.commit()

            results_summary.append({
                "file": filename,
                "notes": note,
                "image_base64": image_base64,
                "predictions": [r.to_json() for r in model_results]
            })

        return {"status": "ok", "upload_id": new_upload.upload_id, "results": results_summary}

    except Exception as e:
        db.rollback()
        return {"status": "error", "detail": str(e)}
    

    

@router.post("/update-image-notes/")
def update_image_notes(
    upload_id: int = Form(...),
    image_index: int = Form(...),
    note: str = Form(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    xray_images = db.query(XrayImage).filter(XrayImage.upload_id == upload_id).all()
    if not xray_images or image_index >= len(xray_images):
        raise HTTPException(404, "Image not found")
    xray_images[image_index].notes = note
    db.commit()
    return {"status": "ok"}


@router.post("/update-upload-notes/")
def update_upload_notes(
    upload_id: int = Form(...),
    note: str = Form(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    upload = db.query(Upload).filter(Upload.upload_id == upload_id).first()
    if not upload:
        raise HTTPException(404, "Upload not found")
    upload.upload_notes = note
    db.commit()
    return {"status": "ok"}
