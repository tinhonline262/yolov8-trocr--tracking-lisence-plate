# track - yolo + trocr
import numpy as np
import re
import cv2
import torch
import time
from collections import defaultdict, deque
from ultralytics import YOLO
from PIL import Image
from transformers import TrOCRProcessor, VisionEncoderDecoderModel, VisionEncoderDecoderConfig

# ========== PREPROCESS ==========
def preprocess_license_plate(image):
    """Resize + convert GRAY để OCR tốt hơn"""
    try:
        image = cv2.resize(image, (256, 64))
    except:
        pass
    return cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

# ========== LOAD MODELS ==========
video_path = 'test.MOV'
cap = cv2.VideoCapture(video_path)

yolo_model = YOLO('best3.pt')

device = "cuda" if torch.cuda.is_available() else "cpu"
processor = TrOCRProcessor.from_pretrained("microsoft/trocr-small-handwritten", use_fast=False)
ocr_config = VisionEncoderDecoderConfig.from_pretrained("D:\source\yolo\code\checkpoint-6060")
ocr_model = VisionEncoderDecoderModel.from_pretrained("D:\source\yolo\code\checkpoint-6060", config=ocr_config)
ocr_model.to(device)

# ========== TRACKING STATE ==========
plate_history = defaultdict(lambda: deque(maxlen=10))

def get_best_plate(track_id):
    history = plate_history[track_id]
    text = ''
    best_scores = []
    if not history:
        return text, 0

    max_len = max(len(chars) for chars, _ in history)
    dict_score = [defaultdict(float) for _ in range(max_len)]

    for chars, scores in history:
        for i, (char, score) in enumerate(zip(chars, scores)):
            dict_score[i].setdefault(char, []).append(score)

    for i in range(max_len):
        if dict_score[i]:
            best_char = max(dict_score[i], key=lambda c: np.mean(dict_score[i][c]))
            text += best_char
            best_scores.append(np.mean(dict_score[i][best_char]))
    return text, np.mean(best_scores)

# ========== VIDEO OUT ==========
ret, frame = cap.read()
if not ret:
    raise ValueError("Unable to read first frame")

height, width = frame.shape[:2]
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
output_path = 'output_video_trocr.mp4'
out = cv2.VideoWriter(output_path, fourcc, 30.0, (width, height))

# ========== MAIN LOOP ==========
while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    results = yolo_model.track(frame, imgsz=512, conf=0.5, verbose=False, persist=True)
    for r in results:
        boxes = r.boxes
        inference_time = round(r.speed['inference'], 1)

        for box in boxes:
            x_tl, y_tl, x_br, y_br = box.xyxy[0].to(torch.int64).tolist()
            conf = float(box.conf[0])
            track_id = int(box.id[0]) if box.id is not None else -1

            cv2.rectangle(frame, (x_tl, y_tl), (x_br, y_br), (0, 255, 0), 2)

            text = ''
            try:
                start_recognition = time.time()

                plate_region = frame[y_tl:y_br, x_tl:x_br]
                plate_region = preprocess_license_plate(plate_region)
                plate_pil = Image.fromarray(plate_region).convert("RGB")

                pixel_values = processor(plate_pil, return_tensors="pt").pixel_values.to(device)

                with torch.no_grad():
                    ids = ocr_model.generate(pixel_values, max_length=20, do_sample=False)
                    text_raw = processor.batch_decode(ids, skip_special_tokens=True)[0]

                # lọc ký tự
                filtered_chars = []
                filtered_scores = []
                for ch in text_raw:
                    if re.match(r'[A-Za-z0-9]', ch):
                        filtered_chars.append(ch)
                        filtered_scores.append(1.0)  # TrOCR không trả confidence nên gán =1

                if track_id != -1 and filtered_chars:
                    plate_history[track_id].append((filtered_chars, filtered_scores))

                score_best = 0
                if track_id != -1:
                    text, score_best = get_best_plate(track_id)

                end_recognition = time.time()
                recog_time = round(end_recognition - start_recognition, 3)

            except Exception as e:
                print(f"OCR error: {e}")
                recog_time = 0

            if text:
                cv2.putText(
                    img=frame,
                    text=f"{text}-{score_best:.2f}-({round(inference_time + recog_time*1000, 2)}ms)",
                    org=(x_tl, y_tl - 10),
                    fontFace=cv2.FONT_HERSHEY_SIMPLEX,
                    fontScale=1,
                    color=(0, 255, 0),
                    thickness=3
                )

    out.write(frame)

cap.release()
out.release()
print('✅ Done, saved as output_video_trocr.mp4')
