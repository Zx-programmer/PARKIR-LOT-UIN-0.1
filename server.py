"""python server.py  ->  http://localhost:8000
POST /api/counts {"id":"fst","count":9}   GET /api/counts"""
import importlib.util, json, os, re, subprocess, sys, threading, time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
os.chdir(os.path.dirname(os.path.abspath(__file__)))
DATA = {}

class H(SimpleHTTPRequestHandler):
    def reply(self, code, body):
        b = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        if self.path == "/api/counts":
            return self.reply(200, DATA)
        if self.path == "/api/points":
            try:
                with open("points.json") as f:
                    return self.reply(200, json.load(f))
            except (OSError, ValueError):
                return self.reply(200, None)
        rng = re.fullmatch(r"bytes=(\d+)-(\d*)", self.headers.get("Range", ""))
        path = self.translate_path(self.path)
        if rng and path.endswith(".mp4") and os.path.isfile(path):
            size = os.path.getsize(path)
            a, b = int(rng[1]), min(int(rng[2] or size - 1), size - 1)
            if a <= b:
                self.send_response(206)
                self.send_header("Content-Type", "video/mp4")
                self.send_header("Content-Range", f"bytes {a}-{b}/{size}")
                self.send_header("Content-Length", str(b - a + 1))
                self.end_headers()
                with open(path, "rb") as f:
                    f.seek(a)
                    try:
                        self.wfile.write(f.read(b - a + 1))
                    except ConnectionError:
                        pass
                return
        super().do_GET()

    def do_POST(self):
        if self.path.startswith("/api/video/"):
            fid = self.path.rsplit("/", 1)[1]
            size = int(self.headers.get("Content-Length", 0))
            if not re.fullmatch(r"[a-z0-9]+", fid) or not 0 < size <= 200_000_000:
                return self.reply(400, {"error": "video tidak valid (maks 200 MB)"})
            data = self.rfile.read(size)
            if data[4:8] != b"ftyp":
                return self.reply(400, {"error": "bukan file MP4"})
            with open(f"video/{fid}.mp4", "wb") as f:
                f.write(data)
            return self.reply(200, {"ok": True})
        if self.path == "/api/points":
            try:
                j = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                out = {}
                for k, v in j.items():
                    out[str(k)] = {"x": int(v["x"]), "y": int(v["y"])}
                    if "n" in v:
                        name = "".join(c for c in str(v["n"]) if c not in '<>"&')
                        out[str(k)].update(n=name, cap=max(1, int(v["cap"])))
            except Exception:
                return self.reply(400, {"error": "titik tidak valid"})
            with open("points.json", "w") as f:
                json.dump(out, f)
            return self.reply(200, {"ok": True})
        if self.path != "/api/counts":
            return self.reply(404, {"error": "not found"})
        try:
            j = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            fid, n = str(j["id"]), int(j["count"])
            assert n >= 0
        except Exception:
            return self.reply(400, {"error": "butuh id dan count >= 0"})
        DATA[fid] = {"count": n, "ts": time.time()}
        if re.fullmatch(r"live/[\w-]+\.jpg", str(j.get("img", ""))):
            DATA[fid]["img"] = j["img"]
        self.reply(200, {"ok": True})

# Hanya untuk komputer lokal. Tambahkan autentikasi sebelum dibuka ke jaringan.
def run_detector():
    while True:  # nyalakan lagi bila detector berhenti
        subprocess.run([sys.executable, "detector.py"])
        print("Detector berhenti, dicoba lagi dalam 10 detik.")
        time.sleep(10)

server = ThreadingHTTPServer(("127.0.0.1", 8000), H)
if importlib.util.find_spec("ultralytics") and os.path.exists("yolo11s.pt"):
    threading.Thread(target=run_detector, daemon=True).start()
else:
    print("YOLO tidak aktif. Jalankan: pip install -r requirements.txt")
print("Buka http://localhost:8000")
server.serve_forever()
