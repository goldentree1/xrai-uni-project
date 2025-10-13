from fastapi import APIRouter, Request, Depends, HTTPException
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from database.db import get_db
from utils.auth import get_current_user
from models.upload_model import Upload, UploadAccess, XrayImage
from models.user_model import User
import base64
from datetime import datetime, date

def date_tostring(value):
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    return value

router = APIRouter()
templates = Jinja2Templates(directory="views/templates")


@router.get("/my-reports")
def my_reports_page(
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if not current_user or not getattr(current_user, "patient", False):
        raise HTTPException(status_code=403, detail="Unauthorized")

    # Fetch uploads + X-rays
    uploads = (
        db.query(
            Upload.upload_id,
            Upload.upload_name,
            Upload.upload_notes,
            Upload.upload_date,
            XrayImage.xray_id,
            XrayImage.notes,
            XrayImage.prediction,
            XrayImage.bone_name,
            XrayImage.fracture,
            XrayImage.image_data
        )
        .join(UploadAccess, Upload.upload_id == UploadAccess.upload_id)
        .outerjoin(XrayImage, Upload.upload_id == XrayImage.upload_id)
        .filter(UploadAccess.user_id == current_user.user_id)
        .order_by(Upload.upload_date.desc())
        .all()
    )

    report_dict = {}
    for row in uploads:
        if row.upload_id not in report_dict:
            report_dict[row.upload_id] = {
                "upload_id": row.upload_id,
                "upload_name": row.upload_name,
                "upload_notes": row.upload_notes,
                "upload_date": date_tostring(row.upload_date),
                "images": []
            }

        if row.xray_id is not None:
            # Just include the predictions raw
            raw_preds = row.prediction or ""
            image_base64 = base64.b64encode(row.image_data).decode("utf-8") if row.image_data else None

            report_dict[row.upload_id]["images"].append({
                "xray_id": row.xray_id,
                "notes": row.notes or "",
                "bone_name": row.bone_name,
                "fracture": row.fracture,
                "image_base64": image_base64,
                "predictions": raw_preds
            })

    reports = list(report_dict.values())
    return templates.TemplateResponse(
        "myreports.html",
        {"request": request, "reports": reports, "current_user": current_user}
    )


@router.delete("/delete-upload/{upload_id}")
def delete_upload(upload_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if not current_user or not getattr(current_user, "patient", False):
        raise HTTPException(status_code=403, detail="Not authorized")

    # Cascading delete
    db.query(UploadAccess).filter(UploadAccess.upload_id == upload_id).delete()
    db.query(XrayImage).filter(XrayImage.upload_id == upload_id).delete()
    db.query(Upload).filter(Upload.upload_id == upload_id).delete()
    db.commit()
    return {"status": "ok"}
