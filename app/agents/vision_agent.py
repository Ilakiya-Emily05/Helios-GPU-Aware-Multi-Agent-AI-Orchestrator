import torch
import numpy as np
import cv2

# Load YOLO model ONCE (not every request)
device = "cuda" if torch.cuda.is_available() else "cpu"
model = torch.hub.load("ultralytics/yolov5", "yolov5s", pretrained=True)
model.to(device)


def process_image(file_bytes: bytes | None = None):
    if file_bytes is None:
        return {
            "agent": "Vision Agent",
            "mode": "no-input",
            "device": device,
            "detected_objects": [],
            "message": "No image provided"
        }

    # Convert bytes → image
    np_arr = np.frombuffer(file_bytes, np.uint8)
    image = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

    if image is None:
        return {
            "agent": "Vision Agent",
            "error": "Invalid image file",
        }

    # Run YOLO detection
    results = model(image)

    detections = []
    for *box, conf, cls in results.xyxy[0]:
        detections.append({
            "label": model.names[int(cls)],
            "confidence": round(float(conf), 3)
        })

    return {
        "agent": "Vision Agent",
        "mode": "real-detection",
        "device": device,
        "total_objects": len(detections),
        "detected_objects": detections
    }