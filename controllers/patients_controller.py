from fastapi import APIRouter, Request, Depends
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from sqlalchemy import text
from database.db import get_db
from models.user_model import User
import base64 # used for image
import os

DB_SCHEMA = os.getenv('DB_SCHEMA', 'lyaan760')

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
            SET search_path TO :schema ;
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
            results = db.execute(sql, {'schema':f'{DB_SCHEMA}' ,"doctor_id": user_session['user_id']})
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



def check_xray_permission(xray_id:int , user_id:int, doctor:bool ,db: Session) -> bool:
    permission = False
    #If they are a doctor just check if they are the same healthcare provider
    if doctor:
        try:
            sql = text("""
                SET search_path TO :schema ;
                SELECT EXISTS (
                    SELECT 1
                    FROM upload u
                    JOIN doctors d_owner ON u.upload_owner = d_owner.user_id
                    JOIN doctors d_checker ON d_checker.user_id = :doctor_id
                    WHERE u.upload_id = :xray_id
                    AND d_owner.healthcare_provider = d_checker.healthcare_provider
                ) AS same_provider;
            """)
            results = db.execute(sql, {'schema':f'{DB_SCHEMA}' ,"doctor_id": user_id, "xray_id": xray_id})
            permission = results.fetchone()[0]
            #Permission granted return early
            if permission:
                return permission

        except Exception as e:
            print(f"Failed to get DB {e}")

    #Users and Doctors who have been shared acess
    try:
        sql = text("""
            SELECT EXISTS (
                SELECT 1
                FROM upload
                WHERE upload_id = :xray_id
                AND upload_owner = :user_id
            ) AS is_owner;
        """)

        results = db.execute(sql, {'schema':f'{DB_SCHEMA}' ,"user_id": user_id, "xray_id": xray_id})
        permission = results.fetchone()[0]


    except Exception as e:
        print(f"DB error in fetching users_acess {e}")



    return permission

def fetch_xray_byID(xray_id:int, db:Session) -> list:
    if xray_id:
        try:
            sql = text("""
                SET search_path TO :schema ;
                SELECT u.* ,
                    us.first_name,
                    us.last_name
                FROM upload u
                JOIN users us ON us.user_id = u.upload_owner
                WHERE u.upload_id = :xray_id ;
            """)
            results = db.execute(sql, {'schema':f'{DB_SCHEMA}' ,"xray_id": xray_id})
            upload_list = results.fetchone()

            sql = text("""
                SET search_path TO :schema ;
                SELECT *
                FROM xray_image
                WHERE upload_id = :xray_id ;
            """)
            results = db.execute(sql, {'schema':f'{DB_SCHEMA}' ,"xray_id": xray_id})
            xray_image_list = results.fetchall()

            return upload_list, xray_image_list

        except Exception as e:
            print(f"Database error fetch_xray_byID : {e}")

    return [], []

'''
Function: memory_to_base64 takes a memory view which is the memory address of an image and converts to a Base 64 String
Params:
    image: memoryview
        a memory address of an image to be converted to base 64
Returns:
    return: str
        base64 image string to be used in the web html

'''
def memory_to_base64(image : memoryview) -> str:
    image_bytes = image.tobytes()
    image_b64 = base64.b64encode(image_bytes).decode('utf-8')
    return f"data:image/jpeg;base64,{image_b64}"


def formatPaitentData(uploadDetails : list, xrays:list) -> tuple[dict,list]:
    uploadDict = {}
    #print(uploadDetails)
    if uploadDetails:
        doctor = f"{uploadDetails[5]} {uploadDetails[6]}"
        uploadDict = {
            'id' : uploadDetails[0],
            'name': uploadDetails[1],
            'notes': uploadDetails[2],
            'doctor': doctor,
            'date': uploadDetails[4].strftime("%Y-%m-%d")
        }
    xrayList = []
    if xrays:
        for xray in xrays:
            xrayDict = {
                'id': xray[0],
                'notes' : xray[2],
                'date':  xray[3].strftime("%Y-%m-%d") if xray[3] else '',
                'prediction':xray[4],
                'bone':xray[5],
                'fracturBool': xray[6],
                'imageB64': memory_to_base64(xray[7])
            }
            xrayList.append(xrayDict)

    return uploadDict , xrayList


@router.get("/patients", response_class=HTMLResponse)
def patients_page(request: Request, xray_unformmated = Depends(get_xray_list)):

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

@router.post('/patients/{xrayId}/update', response_class=HTMLResponse)
async def update_notes(xrayId, request: Request, db:Session = Depends(get_db)):
    # check session and permission
    user_session = request.session.get('user')
    if not user_session or 'user_id' not in user_session:
        return HTMLResponse('Not logged in', status_code=401)

    permission = check_xray_permission(int(xrayId), user_session['user_id'], user_session.get('role') == 'doctor', db)
    if not permission:
        return HTMLResponse('Forbidden', status_code=403)

    form = await request.form()
    # read fields
    upload_notes = form.get('upload_notes')
    image_notes = form.get('image_notes')
    xray_id = form.get('xray_id')

    try:
        # update upload notes (upload_id is xrayId)
        if upload_notes is not None:
            sql = text("""
                SET search_path TO :schema ;
                UPDATE upload
                SET upload_notes = :notes
                WHERE upload_id = :upload_id;
            """)
            db.execute(sql, {'schema': f'{DB_SCHEMA}', 'notes': upload_notes, 'upload_id': int(xrayId)})

        # update xray image notes if provided
        if xray_id:
            try:
                xi = int(xray_id)
                sql2 = text("""
                    SET search_path TO :schema ;
                    UPDATE xray_image
                    SET notes = :notes
                    WHERE xray_id = :xray_id;
                """)
                db.execute(sql2, {'schema': f'{DB_SCHEMA}', 'notes': image_notes, 'xray_id': xi})
            except ValueError:
                pass

        db.commit()
    except Exception as e:
        print(f"Failed to update notes: {e}")
        # on error, return to page with a 500 or a message
        return HTMLResponse('Failed to update notes', status_code=500)

    # redirect back to the xray page (Post/Redirect/Get)
    return RedirectResponse(url=f"/patients/{xrayId}", status_code=303)

@router.get("/patients/{xrayId}", response_class=HTMLResponse)
def patients_xray_page(xrayId, request: Request, db:Session = Depends(get_db)):
    permission = False
    user_session = request.session.get("user")

    #Check that user_id and role are in user_session making sure its not malformed
    if user_session and 'user_id' in user_session and 'role' in user_session:
        # Checking if the user has permission to access the patientdata to avoid path traversal
        permission = check_xray_permission(xrayId, user_session['user_id'], user_session['role'] == 'doctor',db)
        if permission:
            upload_details, xray_list =fetch_xray_byID(xrayId, db)
            upload_details,xray_list  = formatPaitentData(upload_details, xray_list)
            return templates.TemplateResponse(
                "patientxrays.html",
                {
                "request": request,
                "xrayList": xray_list,
                "uploadDetails": upload_details

                }
            )
        else:
            return templates.TemplateResponse(
                "404.html",
                {"request": request},
                status_code=404
            )
    else:
        return HTMLResponse("Not logged in", status_code=401)