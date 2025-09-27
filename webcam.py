import cv2
import torch
from ultralytics import YOLO
from transformers import TrOCRProcessor, VisionEncoderDecoderModel, VisionEncoderDecoderConfig
from PIL import Image

# Load YOLO model (đổi sang file .pt của bạn)
yolo_model = YOLO('best3.pt')

device = "cuda" if torch.cuda.is_available() else "cpu"
processor = TrOCRProcessor.from_pretrained("microsoft/trocr-small-handwritten", use_fast=False)
ocr_config = VisionEncoderDecoderConfig.from_pretrained("D:\source\yolo\code\checkpoint-6060")
ocr_model = VisionEncoderDecoderModel.from_pretrained("D:\source\yolo\code\checkpoint-6060", config=ocr_config)
ocr_model.to(device)


# Webcam
cap = cv2.VideoCapture(0)  # 0 = default webcam

if not cap.isOpened():
    raise ValueError("Không mở được webcam!")

while True:
    ret, frame = cap.read()
    if not ret:
        break

    # YOLO detect
    results = yolo_model(frame, imgsz=640, conf=0.5)

    for r in results:
        boxes = r.boxes
        for box in boxes:
            x1, y1, x2, y2 = map(int, box.xyxy[0].tolist())
            conf = float(box.conf[0])

            # Crop vùng biển số
            plate_region = frame[y1:y2, x1:x2]
            if plate_region.size == 0:
                continue

            try:
                # Convert sang PIL để đưa vào TrOCR
                pil_img = Image.fromarray(cv2.cvtColor(plate_region, cv2.COLOR_BGR2RGB))
                pixel_values = processor(images=pil_img, return_tensors="pt").pixel_values

                with torch.no_grad():
                    generated_ids = ocr_model.generate(pixel_values, max_length=20, do_sample=False)
                text = processor.batch_decode(generated_ids, skip_special_tokens=True)[0]

            except Exception as e:
                text = f"ERR: {e}"

            # Vẽ bounding box
            cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv2.putText(frame, f"{text}", (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    # Show frame
    cv2.imshow("YOLO + TrOCR", frame)

    # Nhấn q để thoát
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()
