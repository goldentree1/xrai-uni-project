import os
from fastapi import APIRouter, Request, Depends, HTTPException
from fastapi.templating import Jinja2Templates
from sqlalchemy import text
from sqlalchemy.orm import Session
from database.db import get_db
from utils.auth import get_current_user

router = APIRouter()
templates = Jinja2Templates(directory="views/templates")
SCHEMA = os.getenv("DB_SCHEMA")  # "lyaan760"

@router.get("/my-reports")
def my_reports_page(
    request: Request,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not current_user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    if not current_user.patient:
        raise HTTPException(status_code=403, detail="Not authorized")

    query = text(f"""
        SELECT 
            u.upload_id,
            u.upload_name,
            u.upload_notes,
            u.upload_date,
            du.first_name || ' ' || du.last_name AS doctor_name,
            xi.xray_id,
            xi.notes AS image_notes,
            xi.prediction,
            xi.bone_name,
            xi.fracture,
            encode(xi.image_data, 'base64')::text AS image_base64
        FROM {SCHEMA}.upload u
        JOIN {SCHEMA}.upload_access ua ON u.upload_id = ua.upload_id
        JOIN {SCHEMA}.users p ON ua.user_id = p.user_id
        JOIN {SCHEMA}.users du ON u.upload_owner = du.user_id
        LEFT JOIN {SCHEMA}.xray_image xi ON u.upload_id = xi.upload_id
        WHERE p.user_id = :patient_id
        ORDER BY u.upload_date DESC
    """)

    try:
        result = db.execute(query, {"patient_id": current_user.user_id})
        rows = result.mappings().all()  # Use .mappings() to access columns as dict
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Database query failed: {e}")

    reports = {}
    for row in rows:
        rid = row["upload_id"]
        if rid not in reports:
            reports[rid] = {
                "upload_id": rid,
                "upload_name": row["upload_name"],
                "upload_notes": row["upload_notes"],
                "upload_date": row["upload_date"],
                "doctor": row["doctor_name"],
                "images": []
            }
        if row["xray_id"]:
            reports[rid]["images"].append({
                "xray_id": row["xray_id"],
                "notes": row["image_notes"],
                "prediction": row["prediction"],
                "bone_name": row["bone_name"],
                "fracture": row["fracture"],
                "image_base64": row["image_base64"]
            })

    return templates.TemplateResponse(
        "myreports.html",
        {
            "request": request,
            "current_user": current_user,
            "reports": list(reports.values()),
            "title": "My X-ray Reports"
        }
    )
