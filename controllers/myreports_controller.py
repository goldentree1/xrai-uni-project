from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from database.db import get_db
from models.user_model import get_user_by_id 

router = APIRouter()

@router.get("/my-reports")
async def my_reports(current_user=Depends(get_user_by_id)):
    if not current_user:
        raise HTTPException(status_code=401, detail="Not authenticated")

    if not current_user.get("patient", False):
        raise HTTPException(status_code=403, detail="Not authorized")

    query = text("""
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
            encode(xi.image_data, 'base64') AS image_base64
        FROM upload u
        JOIN upload_access ua ON u.upload_id = ua.upload_id
        JOIN users p ON ua.user_id = p.user_id
        JOIN users du ON u.upload_owner = du.user_id
        LEFT JOIN xray_image xi ON u.upload_id = xi.upload_id
        WHERE p.user_id = :patient_id
        ORDER BY u.upload_date DESC
    """)

    rows = await get_db.fetch_all(query, values={"patient_id": current_user["user_id"]})
    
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

    return list(reports.values())
