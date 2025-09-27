from transformers import TrOCRProcessor, VisionEncoderDecoderModel, VisionEncoderDecoderConfig
from PIL import Image
import torch
import cv2
import time

# Load processor (có thể dùng cùng processor gốc hoặc trong checkpoint)
processor = TrOCRProcessor.from_pretrained("microsoft/trocr-small-handwritten", use_fast=False)

# Load model từ checkpoint fine-tune

device = "cuda" if torch.cuda.is_available() else "cpu"
model_config = VisionEncoderDecoderConfig.from_pretrained("checkpoint-6060")
model = VisionEncoderDecoderModel.from_pretrained("checkpoint-6060", config= model_config)
model.to(device)

# Test với 1 ảnh
image = Image.open("image.png").convert("RGB")
pixel_values = processor(image, return_tensors="pt").pixel_values.to(device)
start_time = time.time()
# Generate text
generated_ids = model.generate(pixel_values)
generated_text = processor.batch_decode(generated_ids, skip_special_tokens=True)[0]
end_time = time.time()
elapsed = (end_time - start_time) * 1000  # ms
print(f"OCR time: {elapsed:.2f} ms")
print("Kết quả OCR:", generated_text)
