# import os , json, shutil
# from fastapi import FastAPI, File, UploadFile , HTTPException
# from ultralytics import YOLO

# app = FastAPI()
# MODEL_PATH = "yolo11n-300epoch.pt"
# model = YOLO(MODEL_PATH)

# @app.get("/")
# def read_root():
#     return {"Hello": "World"}


# UPLOAD_DIR = "uploads"
# os.makedirs(UPLOAD_DIR, exist_ok=True)

# @app.post("/upload-image/")
# async def upload_image(file: UploadFile = File(...)):
#     # Build file path
#     filename = os.path.basename(file.filename)
#     file_path = os.path.join(UPLOAD_DIR, filename)

#     # Save file to disk
#     with open(file_path, "wb") as buffer:
#         shutil.copyfileobj(file.file, buffer)

#     try:

#         results = model(file_path)

#         payload = []
#         for r in results:
#             payload.append({
#                 "speed": r.speed,
#                 "predictions": json.loads(r.to_json())  # JSON-serializable
#             })

#         return {"file": filename, "results": payload}
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"Inference failed: {e}")
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from controllers import homepage_controller, xrai_controller, loginpage_controller, signup_page_controller

app = FastAPI()

# Load static files like CSS, images, etc.
app.mount("/static", StaticFiles(directory="static"), name="static")

# Routes
app.include_router(homepage_controller.router)
app.include_router(xrai_controller.router)
app.include_router(loginpage_controller.router)
app.include_router(signup_page_controller.router)
