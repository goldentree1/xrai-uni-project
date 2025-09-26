from fastapi import APIRouter, Request, Depends
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy import text
from database.db import get_db
from models.user_model import User

router = APIRouter()
templates = Jinja2Templates(directory="views/templates")

'''
Fuction: Returns a list of all xray uploads from the healtcare provider the doctor works for

Params:
    request: Request
        used to get session infomation specificly the user_id
    db: Session
        A database connection session used to execute a query to collect all the uploads from a doctors healthcare provider

Returns:
    xrayList: list
        a list containing the all the upload table data. or empty if an error occurs.
'''
def get_xray_list(request: Request , db: Session = Depends(get_db)) -> list:
    user_session = request.session.get("user")
    xrayList = []
    if user_session and 'user_id' in user_session:
        sql = text("""
            SELECT u.upload_id,
                   u.upload_name,
                   u.upload_date,
                   us.first_name,
                   us.last_name
            FROM upload u
            JOIN doctors d ON u.upload_owner = d.user_id
            JOIN users us ON d.user_id = us.user_id
            WHERE d.healthcare_provider = (
                SELECT healthcare_provider
                FROM doctors
                WHERE user_id = :doctor_id
            )
        """)

        try:
            #Executes the query above and returns all results from the upload table.
            results = db.execute(sql, {"doctor_id": user_session['user_id']})
            xrayList = results.fetchall()
            return xrayList
        except Exception as e:
            print(f"DB Failed to return xray list: {e}")
            return xrayList
    else:
        print("user_id not found in session")
        return xrayList

'''
Fuction: Returns a list containing a formated dict of the database result and a list of doctors

Params:
    xray_list: list
        a list containing the all the upload table data from the database that is unformatted.

Returns:
    returnList: list
        a list containing a dict of xray uploads with id,name,doctor and date
    doctor: list
        a list of the unique first + last name of doctors
'''
def format_xray_list(xray_list : list) -> list:
    if xray_list == [] or not xray_list:
        return []

    returnList = []
    doctorList = []
    for item in xray_list:
        doctor = f"{item[3]} {item[4]}"
        if doctor not in doctorList:
            doctorList.append(doctor)
        formated_dict = {
            "id": item[0],
            "name": item[1],
            "doctor" : doctor,
            "date": item[2].strftime("%Y-%m-%d")
        }
        returnList.append(formated_dict)

    return returnList, doctorList




@router.get("/patients", response_class=HTMLResponse)
def profile_page(request: Request, xray_unformmated = Depends(get_xray_list)):

    if not xray_unformmated:
        return HTMLResponse("Not logged in", status_code=401)

    formatted_xray_list , doctor_list = format_xray_list(xray_unformmated)
    # Fields to display
    # upload_id , Upload_name, doctor: first_name + last_name , Upload_date.
    return templates.TemplateResponse(
        "patients.html",
        {
         "request": request,
         "xray": formatted_xray_list,
         "doctors": doctor_list

        }
    )

