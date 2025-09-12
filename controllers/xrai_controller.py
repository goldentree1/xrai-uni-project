from fastapi import APIRouter, Request, UploadFile, File, Form, Depends, HTTPException, Query
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from database.db import get_db
from models.user_model import User
from models.upload_model import Upload, UploadAccess, XrayImage
from models.yolo_model import model
from utils.auth import get_current_user
from sqlalchemy import or_
import os, shutil, json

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
        {
            "request": request,
            "current_user": current_user,
            "title": "X-ray Upload"
        }
    )


@router.get("/search-patients")
def search_patients(q: str = Query(..., min_length=1), db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if not current_user or not current_user.doctor:
        raise HTTPException(status_code=403, detail="Only doctors can search patients")

    results = db.query(User).filter(User.patient, User.name.ilike(f"%{q}%")).all()
    # Return name + DOB + user_id
    return [
        {"user_id": p.user_id, "name": p.name, "dob": p.date_of_birth.strftime("%Y-%m-%d")}
        for p in results
    ]


@router.post("/upload-image/")
def upload_image(
    files: list[UploadFile] = File(...),
    patient_id: int = Form(...),
    upload_notes: str = Form(""),
    image_notes: list[str] = Form(None),
    post_notes: list[str] = Form(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not current_user or not current_user.doctor:
        raise HTTPException(status_code=403, detail="Only doctors can upload X-rays")

    new_upload = Upload(
        upload_name=files[0].filename if files else "Unnamed Upload",
        upload_notes=upload_notes,
        upload_owner=current_user.user_id
    )
    db.add(new_upload)
    db.commit()
    db.refresh(new_upload)

    patient_access = UploadAccess(
        upload_id=new_upload.upload_id,
        user_id=patient_id,
        permissions=1
    )
    db.add(patient_access)
    db.commit()

    results_summary = []

    for idx, file in enumerate(files):
        filename = os.path.basename(file.filename)
        file_path = os.path.join(UPLOAD_DIR, filename)
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        pre_note = image_notes[idx] if image_notes and len(image_notes) > idx else ""
        post_note = post_notes[idx] if post_notes and len(post_notes) > idx else ""

        results = model(file_path)

        for r in results:
            xray_record = XrayImage(
                upload_id=new_upload.upload_id,
                notes=pre_note + " | Post-scan: " + post_note,
                prediction=json.dumps(r.to_json()),
                image_data=open(file_path, "rb").read()
            )
            db.add(xray_record)
        db.commit()

        results_summary.append({"file": filename, "notes": pre_note, "post_notes": post_note})

    return {"status": "ok", "upload_id": new_upload.upload_id, "results": results_summary}

@router.get("/search-patients")
def search_patients(
    q: str = Query(..., min_length=1),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not current_user or not current_user.doctor:
        raise HTTPException(status_code=403, detail="Only doctors can search patients")

    # Query patients with name like q
    patients = db.query(User).filter(
        User.name.ilike(f"%{q}%"),
        User.patient == True
    ).limit(10).all()

    # Return as JSON: name, dob, user_id
    results = [{"name": p.name, "dob": p.dob.strftime("%Y-%m-%d") if p.dob else "N/A", "user_id": p.user_id} for p in patients]

    return results
