from fastapi import FastAPI, UploadFile, File
import face_recognition
import numpy as np

app = FastAPI(title="Face Detection API", version="1.0")

@app.get("/")
def home():
    return {"message": "Welcome to Face Detection API 👋"}

@app.post("/detect-face")
async def detect_face(file: UploadFile = File(...)):
    # Read file bytes
    image_data = await file.read()

    # Load image into numpy array
    image = face_recognition.load_image_file(file.file)

    # Detect faces (returns list of (top, right, bottom, left))
    face_locations = face_recognition.face_locations(image)

    results = []
    for (top, right, bottom, left) in face_locations:
        width = right - left
        height = bottom - top
        center_x = left + width / 2
        center_y = top + height / 2

        results.append({
            "x": left,
            "y": top,
            "width": width,
            "height": height,
            "center_x": center_x,
            "center_y": center_y
        })

    return {
        "faces_detected": len(results),
        "faces": results
    }
