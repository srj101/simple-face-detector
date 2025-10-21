from fastapi import FastAPI, UploadFile, File
import numpy as np
import cv2
import mediapipe as mp

app = FastAPI(title="Face Detection + Landmarks API")

mp_face_detection = mp.solutions.face_detection
mp_face_mesh = mp.solutions.face_mesh

@app.post("/detect-face")
async def detect_face(file: UploadFile = File(...)):
    # Read image
    image_bytes = await file.read()
    np_arr = np.frombuffer(image_bytes, np.uint8)
    img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    results_list = []

    # Face detection
    with mp_face_detection.FaceDetection(model_selection=1, min_detection_confidence=0.5) as face_detector:
        detection_results = face_detector.process(img_rgb)

        if detection_results.detections:
            # Face mesh for landmarks
            with mp_face_mesh.FaceMesh(static_image_mode=True) as face_mesh:
                mesh_results = face_mesh.process(img_rgb)

            for det_idx, detection in enumerate(detection_results.detections):
                bbox = detection.location_data.relative_bounding_box
                h, w, _ = img.shape
                x = int(bbox.xmin * w)
                y = int(bbox.ymin * h)
                width = int(bbox.width * w)
                height = int(bbox.height * h)
                center_x = x + width // 2
                center_y = y + height // 2

                face_landmarks = []
                if mesh_results.multi_face_landmarks:
                    mesh = mesh_results.multi_face_landmarks[det_idx]
                    for lm in mesh.landmark:
                        face_landmarks.append({
                            "x": int(lm.x * w),
                            "y": int(lm.y * h),
                            "z": float(lm.z)
                        })

                results_list.append({
                    "x": x,
                    "y": y,
                    "width": width,
                    "height": height,
                    "center_x": center_x,
                    "center_y": center_y,
                    "landmarks": face_landmarks
                })

    return {
        "faces_detected": len(results_list),
        "faces": results_list
    }
