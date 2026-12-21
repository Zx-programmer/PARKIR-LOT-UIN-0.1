"""Satu model YOLO menganalisis semua video. Dijalankan otomatis oleh server.py."""
import json, os, time, urllib.request
import cv2
from ultralytics import YOLO

os.chdir(os.path.dirname(os.path.abspath(__file__)))
VEHICLES = [2, 3, 5, 7]  # mobil, motor, bus, truk
os.makedirs("live", exist_ok=True)

def sources():
    with open("videos.json") as f:
        mapping = json.load(f)
    groups = {}
    for pid, path in mapping.items():
        own = f"video/{pid}.mp4"
        groups.setdefault(own if os.path.exists(own) else path, []).append(pid)
    return groups

model = YOLO("yolo11s.pt")
videos = []
for path, ids in sources().items():
    cap = cv2.VideoCapture(path)
    frames, fps = cap.get(cv2.CAP_PROP_FRAME_COUNT), cap.get(cv2.CAP_PROP_FPS)
    if frames and fps:
        videos.append((path, ids, cap, fps, frames / fps))
    else:
        print("Video gagal dibuka:", path)

while videos:
    for path, ids, cap, fps, length in videos:
        # posisi mengikuti jam, sama seperti pemutar di website
        cap.set(cv2.CAP_PROP_POS_FRAMES, int((time.time() % length) * fps))
        ok, frame = cap.read()
        if not ok:
            continue
        result = model(frame, conf=0.15, imgsz=1920, max_det=1000, classes=VEHICLES, verbose=False)[0]
        n = len(result.boxes)
        img = "live/" + os.path.splitext(os.path.basename(path))[0] + ".jpg"
        cv2.imwrite(img + ".tmp.jpg", result.plot(line_width=2, labels=False))
        try:
            os.replace(img + ".tmp.jpg", img)
        except OSError:
            pass  # file sedang dibaca browser (Windows)
        print(f"{path}: {n} kendaraan")
        for pid in ids:
            body = json.dumps({"id": pid, "count": n, "img": img}).encode()
            try:
                urllib.request.urlopen(urllib.request.Request(
                    "http://127.0.0.1:8000/api/counts", body, {"Content-Type": "application/json"}), timeout=2)
            except OSError as e:
                print("Server tidak terjangkau:", e)
    time.sleep(0.5)
