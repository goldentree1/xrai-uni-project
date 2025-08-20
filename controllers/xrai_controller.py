import os, json, shutil
from fastapi import APIRouter, File, UploadFile, HTTPException
from models.yolo_model import model

router = APIRouter()

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/upload-image/")
async def upload_image(file: UploadFile = File(...)):
    filename = os.path.basename(file.filename)
    file_path = os.path.join(UPLOAD_DIR, filename)

    # Save uploaded file
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:

        results = model(file_path)

        payload = []
        for r in results:
            payload.append({
                "speed": r.speed,
                "predictions": json.loads(r.to_json())  # JSON-serializable
            })

        return {"file": filename, "results": payload}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Inference failed: {e}")
