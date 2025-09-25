from fastapi import APIRouter, Request, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy import text
from database.db import get_db
from models.user_model import User

router = APIRouter()
templates = Jinja2Templates(directory="views/templates")


def get_xray_list(request: Request , db: Session = Depends(get_db)) -> list:
    user_session = request.session.get("user")
    if user_session['user_id']:
        sql = text("""
            SELECT u.*
            FROM upload u
            JOIN doctors d ON u.upload_owner = d.user_id
            WHERE d.healthcare_provider = (
                SELECT healthcare_provider
                FROM doctors
                WHERE user_id = :doctor_id
            )
        """)

        try:
            results = db.execute(sql, {"doctor_id": user_session['user_id']})
            return results.fetchall()
        except Exception as e:
            print(f"Failed to return xray list: {e}")
            return []
    else:
        print("user_id not found in session")
        return []

@router.get("/patients", response_class=HTMLResponse)
def profile_page(request: Request, xray_info = Depends(get_xray_list)):

    if not xray_info:
        return HTMLResponse("Not logged in", status_code=401)

    print(xray_info)

    return templates.TemplateResponse(
        "patients.html",
        {"request": request}
    )

