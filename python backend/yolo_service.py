from fastapi import FastAPI
from ultralytics import YOLO
from pydantic import BaseModel
import base64
import cv2
import numpy as np
from fastapi.middleware.cors import CORSMiddleware
from io import BytesIO
from PIL import Image
from pyzbar.pyzbar import decode
from datetime import datetime
import re
import sys, os
import requests

# LOG_API_URL = "http://localhost:5000/api/log/logs/add"


if getattr(sys, 'frozen', False):
    # Running as exe
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def sanitize_filename(name: str) -> str:
    # Replace invalid characters with underscore
    return re.sub(r'[\\/*?:"<>|]', "_", name)


app = FastAPI()

# ✅ Enable CORS
origins = [
    "http://localhost:3000",  # React dev server
    "http://127.0.0.1:3000",  # sometimes React runs here
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,   # or ["*"] to allow all origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ImageData(BaseModel):
    ImageBase64: str

SAVE_DIR = r"D:\EIAS"
SAVE_DIR2 = r"../public/images"
MODEL_DIR = os.path.join(SAVE_DIR, "model")
MODEL_8_PINS_FILE = "8_pin.pt" 
MODEL_4_PINS_FILE = "4_pin.pt"
MODEL_3_PINS_FILE = "3_pin.pt"
MODEL_2_PINS_FILE = "2_pin.pt"

# MODEL_FILE = "best detect connector (1).pt" 
# MODEL_3_PINS_CONNECTOR_FILE = "best detect connector (1).pt" 
# SEC_MODEL_FILE = "best 3 pin (1).pt"
# SEC_MODEL_PATH = os.path.join(MODEL_DIR, SEC_MODEL_FILE)

MODEL_8_PINS_PATH = os.path.join(MODEL_DIR, MODEL_8_PINS_FILE)
MODEL_4_PINS_PATH = os.path.join(MODEL_DIR, MODEL_4_PINS_FILE)
MODEL_3_PINS_PATH = os.path.join(MODEL_DIR, MODEL_3_PINS_FILE)
MODEL_2_PINS_PATH = os.path.join(MODEL_DIR, MODEL_2_PINS_FILE)
# MODEL_3_PINS_CONNECTOR_PATH = os.path.join(MODEL_DIR, MODEL_3_PINS_CONNECTOR_FILE)
# MODEL_PATH = os.path.join(MODEL_DIR, MODEL_FILE)
QR_MODEL_PATH = os.path.join(MODEL_DIR, "qr with bar.pt")

# Ensure model folder exists
if not os.path.exists(MODEL_DIR):
    os.makedirs(MODEL_DIR, exist_ok=True)
    print(f"Created model directory at: {MODEL_DIR}")

# model = YOLO(MODEL_PATH)
# model_3_pin_conn = YOLO(MODEL_3_PINS_CONNECTOR_PATH)
model_8_pin = YOLO(MODEL_8_PINS_PATH)
model_4_pin = YOLO(MODEL_4_PINS_PATH)
model_2_pin = YOLO(MODEL_2_PINS_PATH)
model_3_pin = YOLO(MODEL_3_PINS_PATH)
qrmodel = YOLO(QR_MODEL_PATH)

# model_path = os.path.join(BASE_DIR, "best (1).pt")
# model = YOLO(model_path)

class ImageRequest(BaseModel):
    ImageBase64: str
    QRCode: str


@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/detect-4pins")
async def detect_4pin(request: ImageRequest):
    image_data = base64.b64decode(request.ImageBase64)
    image = Image.open(BytesIO(image_data))

    # Run YOLO prediction
    results = model_4_pin.predict(image)

    status=True
    # check for upside down
    for result in results:
        connector_boxes = [box for box in result.boxes if result.names[int(box.cls)] == 'pin']
        pin_boxes = [box for box in result.boxes if result.names[int(box.cls)] == 'connector']
        if connector_boxes:
            connector_box = connector_boxes[0].xyxy[0]
            y_center_connector = (connector_box[1] + connector_box[3]) / 2

            pins_in_upper_half = sum(1 for pin in pin_boxes if (pin.xyxy[0][1] + pin.xyxy[0][3]) / 2 < y_center_connector)

            # Check for upside-down orientation
            if pins_in_upper_half > 0:
                status = False
            else:
                status = True
        

    # Count classes
    counts = {"connector": 0, "pin": 0, "pin_bent": 0}
    for box in results[0].boxes:
        cls_id = int(box.cls[0].item())
        if cls_id == 0:   # pin
            counts["pin"] += 1
        elif cls_id == 2: # pin_bent
            counts["pin_bent"] += 1

    saved_file = None  # default: nothing saved

    # # ✅ Save ORIGINAL image only if 8 pins and 0 bent pins
    # if counts["pin"] == 8 and counts["pin_bent"] == 0:
    # now = datetime.now()
    # IMAGE_DIR = os.path.join(SAVE_DIR, "image/4-pins")
    # year_folder = os.path.join(IMAGE_DIR, str(now.year))
    # month_folder = os.path.join(year_folder, f"{now.month:02d}")
    # day_folder = os.path.join(month_folder, f"{now.day:02d}-{now.month:02d}")
    # os.makedirs(day_folder, exist_ok=True)

    # safe_qr = sanitize_filename(request.QRCode)
    # timestamp = now.strftime("%Y-%m-%d_%H-%M-%S")
    # filename = f"{safe_qr}_{timestamp}.jpg"
    # file_path = os.path.join(day_folder, filename)
    # file_path2 = os.path.join(SAVE_DIR2, filename)

    # # Convert PIL image -> cv2 (BGR) before saving
    # image_cv2 = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
    # cv2.imwrite(file_path, image_cv2)
    # # cv2.imwrite(file_path2, image_cv2)

    # saved_file = file_path
    # saved_file = file_path.replace("\\", "/")
    Status = "NG"
    if status:
        Status="OK"
    # save_log_to_dotnet(request.QRCode, Status, saved_file, "4_pin")

    return {
        "pins": counts["pin"],
        "pin_bent": counts["pin_bent"],
        "saved_file": saved_file,  # None if not saved
        "status": Status,
        "QRCodeData": request.QRCode,
        "model": "BAJAJ_346Ah"
    }


@app.post("/detect-8pins")
async def detect_8pin(request: ImageRequest):
    image_data = base64.b64decode(request.ImageBase64)
    image = Image.open(BytesIO(image_data))

    # Run YOLO prediction
    results = model_8_pin.predict(image)

    # Count classes
    counts = {"pin": 0, "pin_bent": 0}
    for box in results[0].boxes:
        cls_id = int(box.cls[0].item())
        if cls_id == 0:   # pin
            counts["pin"] += 1
        elif cls_id == 1: # pin_bent
            counts["pin_bent"] += 1

    # saved_file = None  # default: nothing saved

    # now = datetime.now()
    # IMAGE_DIR = os.path.join(SAVE_DIR, "image/8-pins")
    # year_folder = os.path.join(IMAGE_DIR, str(now.year))
    # month_folder = os.path.join(year_folder, f"{now.month:02d}")
    # day_folder = os.path.join(month_folder, f"{now.day:02d}-{now.month:02d}")
    # os.makedirs(day_folder, exist_ok=True)

    # safe_qr = sanitize_filename(request.QRCode)
    # timestamp = now.strftime("%Y-%m-%d_%H-%M-%S")
    # filename = f"{safe_qr}_{timestamp}.jpg"
    # file_path2 = os.path.join(SAVE_DIR2, filename)
    # file_path = os.path.join(day_folder, filename)

    # # Convert PIL image -> cv2 (BGR) before saving
    # image_cv2 = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
    # cv2.imwrite(file_path, image_cv2)

    # saved_file = file_path.replace("\\", "/")
    saved_file = ""
    status = "OK" if counts["pin_bent"] == 0 and counts["pin"] == 8 else "NG"
    # save_log_to_dotnet(request.QRCode, status, saved_file, "8_pin")

    return {
        "pins": counts["pin"],
        "pin_bent": counts["pin_bent"],
        "saved_file": saved_file,  # None if not saved
        "status": status,
        "QRCodeData": request.QRCode,
        "model": "BALFM_3.5kWh"
    }

@app.post("/detect-3pins")
async def detect_3pin(request: ImageRequest):
    image_data = base64.b64decode(request.ImageBase64)
    image = Image.open(BytesIO(image_data))

    results = model_3_pin.predict(image)

    # Count classes
    counts = {"pin": 0, "pin_female": 0}
    for box in results[0].boxes:
        cls_id = int(box.cls[0].item())
        if cls_id == 0:   # pin
            counts["pin"] += 1
        elif cls_id == 1: # pin_bent
            counts["pin_female"] += 1
    # saved_file=None
    # now = datetime.now()
    # IMAGE_DIR = os.path.join(SAVE_DIR, "image/3-pins")
    # year_folder = os.path.join(IMAGE_DIR, str(now.year))
    # month_folder = os.path.join(year_folder, f"{now.month:02d}")
    # day_folder = os.path.join(month_folder, f"{now.day:02d}-{now.month:02d}")
    # os.makedirs(day_folder, exist_ok=True)

    # safe_qr = sanitize_filename(request.QRCode)
    # timestamp = now.strftime("%Y-%m-%d_%H-%M-%S")
    # filename = f"{safe_qr}_{timestamp}.jpg"
    # file_path = os.path.join(day_folder, filename)
    # file_path2 = os.path.join(SAVE_DIR2, filename)

    #Convert PIL image -> cv2 (BGR) before saving
    image_cv2 = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
    cv2.imwrite(file_path, image_cv2)
    # cv2.imwrite(file_path2, image_cv2)

    # saved_file = file_path.replace("\\", "/")
    saved_file = ""

    status = "OK" if counts["pin_female"] == 1 and counts["pin"] == 2 else "NG"
    # save_log_to_dotnet(request.QRCode, status, saved_file, "3_pin")

    return {
        "pins": counts["pin"],
        "pin_female": counts["pin_female"],
        "status": status,
        "saved_file": saved_file,
        "QRCodeData": request.QRCode,
        "model": "BAJAJ_106Ah"
    }


@app.post("/detect-2pins")
async def detect_2pin(request: ImageRequest):
    image_data = base64.b64decode(request.ImageBase64)
    image = Image.open(BytesIO(image_data))

    # Run YOLO prediction
    # results = model_3_pin_conn.predict(image)
    results = model_2_pin.predict(image)

    # Count classes
    counts = {"pin": 0, "reflection":0 }
    for box in results[0].boxes:
        cls_id = int(box.cls[0].item())
        if cls_id == 0:   # pin
            counts["pin"] += 1
        if cls_id == 1:
            counts["reflection"] += 1
    # saved_file=None
    # now = datetime.now()
    # IMAGE_DIR = os.path.join(SAVE_DIR, "image/2-pins")
    # year_folder = os.path.join(IMAGE_DIR, str(now.year))
    # month_folder = os.path.join(year_folder, f"{now.month:02d}")
    # day_folder = os.path.join(month_folder, f"{now.day:02d}-{now.month:02d}")
    # os.makedirs(day_folder, exist_ok=True)

    # safe_qr = sanitize_filename(request.QRCode)
    # timestamp = now.strftime("%Y-%m-%d_%H-%M-%S")
    # filename = f"{safe_qr}_{timestamp}.jpg"
    # file_path = os.path.join(day_folder, filename)
    # file_path2 = os.path.join(SAVE_DIR2, filename)

    # #Convert PIL image -> cv2 (BGR) before saving
    # image_cv2 = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
    # cv2.imwrite(file_path, image_cv2)
    # # cv2.imwrite(file_path2, image_cv2)

    # # saved_file = file_path.replace("\\", "/")
    saved_file = ""

    status = "OK" if counts["pin"] >= 2 and counts["pin"] <= 3 else "NG"
    # save_log_to_dotnet(request.QRCode, status, saved_file, "2_pin")

    return {
        "pins": counts["pin"],
        "reflection": counts["reflection"],
        "status": status,
        "saved_file": saved_file,
        "QRCodeData": request.QRCode,
        "model": "EILGen2.0"  # None if not saved
    }


@app.post("/read-qr/")
def detect_and_decode(data: ImageData):
    try:
        # Step 0: Convert base64 → OpenCV image
        image_bytes = base64.b64decode(data.ImageBase64)
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        # Step 1: YOLO detection
        results = qrmodel.predict(img, conf=0.25)
        boxes = results[0].boxes.xyxy.cpu().numpy()  # [x1, y1, x2, y2]

        decoded_results = []

        for (x1, y1, x2, y2) in boxes:
            # Step 2: Crop QR region
            crop = img[int(y1):int(y2), int(x1):int(x2)]

            # Step 3: Preprocess
            gray = cv2.cvtColor(crop, cv2.COLOR_BGR2GRAY)
            _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

            # Step 4: Decode with pyzbar
            decoded = decode(thresh)
            for d in decoded:
                full_data = d.data.decode("utf-8")
                first_value = full_data.split(",")[0]
                decoded_results.append({
                    "full_data": full_data,
                    "data": first_value,
                    "type": d.type,
                    "bbox": [int(x1), int(y1), int(x2), int(y2)]
                })

        return {"decoded": decoded_results}

    except Exception as e:
        return {"error": str(e)}

async def read_qr(data: ImageData):
    try:
        # Decode base64 → numpy array
        img_bytes = base64.b64decode(data.ImageBase64)
        nparr = np.frombuffer(img_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        # ✅ Preprocessing to reduce glare
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        gray = cv2.equalizeHist(gray)
        processed = cv2.adaptiveThreshold(
            gray, 255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY, 31, 10
        )
        processed = cv2.GaussianBlur(processed, (3, 3), 0)

        # ✅ Save temporarily because Dynamsoft expects file path
        tmp_path = "temp_qr.jpg"
        cv2.imwrite(tmp_path, processed)

        # ✅ Initialize Dynamsoft CaptureVisionRouter
        cvr_instance = CaptureVisionRouter()
        result = cvr_instance.capture(tmp_path, EnumPresetTemplate.PT_READ_BARCODES.value)

        results = []

        if result.get_error_code() == EnumErrorCode.EC_OK:
            barcode_result = result.get_decoded_barcodes_result()
            if barcode_result:
                items = barcode_result.get_items()
                for item in items:
                    full_data = item.get_text()
                    first_value = full_data.split(",")[0]  # only before first comma
                    results.append({
                        "full_data": full_data,
                        "data": first_value,
                        "format": item.get_format_string()
                    })
        else:
            # Fallback to Pyzbar if Dynamsoft fails
            decoded = decode(img)
            for barcode in decoded:
                full_data = barcode.data.decode("utf-8")
                first_value = full_data.split(",")[0]
                results.append({
                    "full_data": full_data,
                    "data": first_value,
                    "format": barcode.type
                })

        return {"decoded": results}

    except Exception as e:
        return {"error": str(e)}

# Read qr Dynamsoft
# @app.post("/read-qr/")
# async def read_qr(data: ImageData):
#     try:
#         # Decode base64 → numpy array
#         img_bytes = base64.b64decode(data.ImageBase64)
#         nparr = np.frombuffer(img_bytes, np.uint8)
#         img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

#         # ✅ Save temporarily because CaptureVisionRouter expects file path
#         tmp_path = "temp_qr.jpg"
#         cv2.imwrite(tmp_path, img)

#         # ✅ Create a CaptureVisionRouter instance
#         cvr_instance = CaptureVisionRouter()

#         # ✅ Run barcode detection
#         result = cvr_instance.capture(tmp_path, EnumPresetTemplate.PT_READ_BARCODES.value)

#         results = []

#         if result.get_error_code() == EnumErrorCode.EC_OK:
#             barcode_result = result.get_decoded_barcodes_result()
#             if barcode_result:
#                 items = barcode_result.get_items()
#                 for item in items:
#                     full_data = item.get_text()
#                     first_value = full_data.split(",")[0]  # only before first comma
#                     results.append({
#                         "full_data": full_data,
#                         "data": first_value,
#                         "format": item.get_format_string()
#                     })
#         else:
#             return {"error": result.get_error_string()}

#         return {"decoded": results}

    except Exception as e:
        return {"error": str(e)}

# @app.post("/read-qr/")
# async def read_qr(data: ImageData):
#     try:
#         # Decode base64 → numpy array
#         img_bytes = base64.b64decode(data.ImageBase64)
#         nparr = np.frombuffer(img_bytes, np.uint8)
#         img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

#         # ✅ Preprocessing to reduce glare
#         gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

#         # Histogram equalization → balance brightness
#         gray = cv2.equalizeHist(gray)

#         # Reduce glare with adaptive thresholding
#         processed = cv2.adaptiveThreshold(
#             gray, 255,
#             cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
#             cv2.THRESH_BINARY, 31, 10
#         )

#         # Optional: light blur to remove sharp glare edges
#         processed = cv2.GaussianBlur(processed, (3, 3), 0)

#         # Decode barcode
#         decoded = decode(img)
#         results = []

#         for barcode in decoded:
#             full_data = barcode.data.decode("utf-8")
            
#             # ✅ Take only the part before the first comma
#             first_value = full_data.split(",")[0]

#             results.append({
#                 "full_data": full_data,   # original full QR string
#                 "data": first_value,  # extracted value before comma
#                 "type": barcode.type
#             })

#         return {"decoded": results}

#     except Exception as e:
#         return {"error": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=5001, reload=False)
