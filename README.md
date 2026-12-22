# 🚗 PARKIR-LOT-UIN-0.1

> **A Computer Vision and YOLO11s-based prototype for monitoring, detecting, and estimating parking availability across the UIN Syarif Hidayatullah Jakarta campus.**

![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python&logoColor=white)
![YOLO](https://img.shields.io/badge/YOLO-11s-00FFFF?logo=yolo&logoColor=black)
![OpenCV](https://img.shields.io/badge/OpenCV-Video%20Processing-green?logo=opencv&logoColor=white)
![Status](https://img.shields.io/badge/Status-Prototype%20%2F%20Demo-orange)

---

## 📖 Project Overview

Finding an available parking spot during peak academic hours at **UIN Syarif Hidayatullah Jakarta (Campus I – Ciputat)** can be time-consuming and inefficient, as manual monitoring does not scale well across multiple parking zones.

**SMART PARKING UIN JAKARTA** (`PARKIR-LOT-UIN-0.1`) is a prototype designed to explore how **Computer Vision** and **Object Detection (YOLO11s)** can automate vehicle counting and present parking occupancy insights through an interactive web dashboard.

### Objectives
- Automate vehicle detection and counting from video streams.
- Provide a centralized web interface to monitor parking zones across campus.
- Demonstrate an end-to-end pipeline connecting Computer Vision inference, a local HTTP API backend, and a visual campus map dashboard.

---

## ✨ Key Features

Based on the current implementation, the system includes the following features:

- **Interactive Parking Dashboard (`index_2.html`)** — Five-section web interface (`Overview`, `Campus Map`, `Parking Monitoring`, `Statistics`, and `About System`) displaying parking availability summaries for the Ciputat campus.
- **Interactive Campus Map** — Supports panning, zooming, and managing parking zone locations directly on the map.
- **Parking Point Management** — Add, edit, and delete parking point markers on the campus map.
- **YOLO11s Vehicle Detection (`detector_2.py`)** — Uses a single loaded `yolo11s.pt` model to analyze all configured video sources.
- **Multi-Class Vehicle Detection** — Detects **cars, motorcycles, buses, and trucks** (COCO classes `[2, 3, 5, 7]`).
- **Frame Synchronization** — Aligns video frame positions with system time (`time.time()`) so visual detections stay synchronized with the web video player.
- **Atomic Live Frame Output** — Writes annotated detection frames to the `live/` directory via temporary `.tmp.jpg` files and `os.replace()` for safe concurrent reading on Windows.
- **Automatic Backend Reporting** — Periodically posts vehicle counts (`count`), parking point `id`, and annotated image paths (`img`) to the backend API (`http://127.0.0.1:8000/api/counts`).
- **Parking Statistics & Capacity View** — Aggregates vehicle counts and presents parking zone information through the dashboard interface.

---

## 🏗️ System Architecture

The diagram below illustrates how the video sources, Computer Vision detector, Python HTTP backend, local storage, and web dashboard interact:

```mermaid
flowchart LR
    subgraph Sources["📥 Video & Config Sources"]
        V["Video Sources\n(videos.json / video/{pid}.mp4)"]
        P["Parking Points Config\n(points.json)"]
    end

    subgraph CV["🧠 Computer Vision Pipeline (detector_2.py)"]
        OCV["OpenCV\nFrame Reading & Time Sync"]
        YOLO["YOLO11s (Ultralytics)\nClasses: 2, 3, 5, 7\nconf=0.15 | imgsz=1920"]
        VIS["Annotator & Safe Write\n(.tmp.jpg → os.replace)"]
    end

    subgraph Storage["💾 Live Output"]
        LIVE["live/*.jpg\n(Annotated Frames)"]
    end

    subgraph Backend["⚙️ Python HTTP Backend (server.py)"]
        API["REST API Server\n(127.0.0.1:8000)"]
    end

    subgraph Frontend["🖥️ Web Dashboard (index_2.html)"]
        UI["Overview | Campus Map\nMonitoring | Statistics | About"]
    end

    V --> OCV
    OCV --> YOLO
    YOLO --> VIS
    VIS --> LIVE
    YOLO -- "POST /api/counts\n{id, count, img}" --> API
    P <--> |"GET / POST /api/points"| API
    LIVE -. "Served to Dashboard" .-> UI
    API <--> |"GET /api/counts\nGET / POST /api/points\nPOST /api/video/{id}"| UI
```

---

## 🔄 System Workflow

```mermaid
flowchart TD
    A([Start: Run server.py]) --> B[Initialize Python HTTP Server on 127.0.0.1:8000]
    B --> C{Check YOLO Dependencies\n& yolo11s.pt Model}
    C -- Available --> D[Launch detector_2.py]
    C -- Missing --> E[Run Dashboard in Demo / Manual Mode]
    D --> F[Load video sources from videos.json\nor video/{pid}.mp4]
    F --> G[Read & synchronize frame\nwith OpenCV & system time]
    G --> H[Run YOLO11s inference\nclasses=2,3,5,7 | conf=0.15 | imgsz=1920]
    H --> I[Count detected vehicles & annotate frame]
    I --> J[Save image atomically to live/\nvia .tmp.jpg → os.replace]
    J --> K[POST count, id, img to /api/counts]
    K --> L[Dashboard fetches /api/counts\n& renders live metrics and map]
    L --> G
    E --> L
```

1. **Server Startup**: The Python HTTP backend (`server.py`) starts on `http://127.0.0.1:8000`.
2. **Dependency Check**: The system checks whether `ultralytics`, `opencv-python`, and the `yolo11s.pt` model file are available.
3. **Detector Execution**: When requirements are met, `detector_2.py` runs and loads video sources defined in `videos.json` (or fallback files in `video/{pid}.mp4`).
4. **Frame Reading & Sync**: OpenCV reads frames aligned with the current system clock to match playback timing on the frontend.
5. **Object Detection**: Each frame is processed by `yolo11s.pt` to detect cars, motorcycles, buses, and trucks.
6. **Annotation & Safe Storage**: Bounding boxes and counts are drawn onto the frame and saved atomically into the `live/` folder.
7. **API Reporting**: Detection results are sent via HTTP `POST` to `/api/counts`.
8. **Dashboard Visualization**: Users open the web dashboard via the server to view parking maps, live detection snapshots, and occupancy statistics.

---

## 🛠️ Technology Stack

| Technology | Role in Project |
| :--- | :--- |
| **Python 3.x** | Core language for the detection engine (`detector_2.py`) and HTTP backend server (`server.py`). |
| **YOLO11s (`yolo11s.pt`)** | Pre-trained object detection model used to identify and count vehicles. |
| **Ultralytics** | Python framework for loading the YOLO11s model and executing inference. |
| **OpenCV (`cv2`)** | Reads video sources, seeks synchronized frames, and saves annotated output images. |
| **HTML5, CSS3, JavaScript** | Powers the interactive web dashboard (`index_2.html`), campus map controls, and API communication. |
| **Python HTTP Server** | Lightweight local backend serving static assets and JSON REST API endpoints. |
| **JSON** | Structured storage for video source mappings (`videos.json`), parking point configs (`points.json`), and API payloads. |

---

## 📂 Project Structure

> **Note:** Items marked *(supporting / required at runtime)* are referenced by the code and need to be prepared locally if not yet included in the repository.

```text
PARKIR-LOT-UIN-0.1/
├── README.md            # Project documentation
├── detector_2.py        # YOLO11s vehicle detection & counting script
├── index_2.html         # Web dashboard UI (Smart Parking UIN Jakarta)
├── server.py            # (Supporting) Python HTTP backend & API server
├── requirements.txt     # (Supporting) Python dependencies list
├── yolo11s.pt           # (Required at runtime) Pre-trained YOLO11s weights
├── videos.json          # (Supporting) Mapping of parking IDs to video sources
├── points.json          # (Supporting) Stored campus parking point configurations
├── video/               # (Supporting) Local demo videos, e.g., video/{pid}.mp4
└── live/                # (Auto-generated) Annotated detection frames (.jpg)
```

---

## 🎯 Object Detection Mechanism

In `detector_2.py`, vehicle detection is configured with the following parameters:

| Parameter | Value | Description |
| :--- | :--- | :--- |
| **Model Weights** | `yolo11s.pt` | Single shared YOLO11s instance used across all video sources. |
| **Target Classes** | `[2, 3, 5, 7]` | COCO classes corresponding to **Car (2)**, **Motorcycle (3)**, **Bus (5)**, and **Truck (7)**. |
| **Confidence Threshold** | `conf = 0.15` | Lower threshold chosen to improve recall on dense or distant parking vehicles. |
| **Input Resolution** | `imgsz = 1920` | High inference resolution to capture small vehicles such as motorcycles. |
| **Max Detections** | `max_det = 1000` | Allows counting up to 1,000 vehicles in a single dense frame. |
| **Safe File Write** | `.tmp.jpg` → `os.replace` | Prevents corrupted/partial image reads when the browser fetches `live/` images on Windows. |

---

## 🔌 Backend & API Documentation

The backend runs on `http://127.0.0.1:8000` and exposes the following endpoints:

| Method | Endpoint | Purpose |
| :--- | :--- | :--- |
| `GET` | `/api/counts` | Retrieve the latest vehicle counts and detection image paths for all parking points. |
| `POST` | `/api/counts` | Submit updated vehicle detection count from `detector_2.py`. |
| `GET` | `/api/points` | Retrieve saved parking point configurations for the campus map. |
| `POST` | `/api/points` | Create, update, or save parking point configurations. |
| `POST` | `/api/video/{id}` | Associate or update the video source for a specific parking point `{id}`. |

### 1. `GET /api/counts`
- **Function:** Returns the latest detected vehicle counts and annotated image references.
- **Response Example:**

```json
{
  "P1": {
    "id": "P1",
    "count": 24,
    "img": "live/P1.jpg"
  }
}
```

### 2. `POST /api/counts`
- **Function:** Used by `detector_2.py` to report vehicle counts per detection cycle.
- **Request Body:**

```json
{
  "id": "P1",
  "count": 24,
  "img": "live/P1.jpg"
}
```

- **Example Usage (`curl`):**

```bash
curl -X POST [http://127.0.0.1:8000/api/counts](http://127.0.0.1:8000/api/counts) \
  -H "Content-Type: application/json" \
  -d '{"id": "P1", "count": 24, "img": "live/P1.jpg"}'
```

### 3. `GET /api/points`
- **Function:** Fetches the list of parking point coordinates and metadata displayed on the Campus Map.
- **Example Usage (`curl`):**

```bash
curl [http://127.0.0.1:8000/api/points](http://127.0.0.1:8000/api/points)
```

### 4. `POST /api/points`
- **Function:** Saves updated parking point markers from the dashboard UI.
- **Request Body:** JSON payload matching the parking point schema managed by `index_2.html`.

### 5. `POST /api/video/{id}`
- **Function:** Uploads or updates the video source configuration associated with parking point `{id}`.
- **Path Parameter:** `id` — Target parking point identifier (e.g., `P1`).

---

## ⚙️ Installation and Setup

### Prerequisites
- **Python 3.9+** installed on your system.
- `pip` package manager.
- Optional: NVIDIA GPU with CUDA for faster YOLO11s inference at `imgsz=1920`.

### Step-by-Step Guide

1. **Clone the repository**

```bash
git clone [https://github.com/Zx-programmer/PARKIR-LOT-UIN-0.1.git](https://github.com/Zx-programmer/PARKIR-LOT-UIN-0.1.git)
cd PARKIR-LOT-UIN-0.1
```

2. **Install Python dependencies**

```bash
pip install -r requirements.txt
```

*(Or install the core detection packages directly:)*

```bash
pip install ultralytics opencv-python
```

3. **Prepare the YOLO11s model**
   Ensure `yolo11s.pt` is in the project root directory (Ultralytics can also download it automatically on first run if internet access is available).

4. **Prepare video sources and configuration**
   - Create a `video/` folder and place your sample videos inside (e.g., `video/P1.mp4`), **or** define paths in `videos.json`.
   - Ensure the `live/` folder exists or can be created automatically by `detector_2.py`.

5. **Run the backend server**

```bash
python server.py
```

6. **Run the detector** *(if not automatically started by `server.py`)*

```bash
python detector_2.py
```

7. **Access the dashboard**
   Open your browser and navigate to:

```text
[http://127.0.0.1:8000](http://127.0.0.1:8000)
```

---

## 🚦 Usage Guide

1. Open the dashboard at `http://127.0.0.1:8000`.
2. Navigate through the five tabs:
   - **Overview** — View overall parking availability summaries for the Ciputat campus.
   - **Campus Map** — Zoom, pan, add, edit, or delete parking zone markers.
   - **Parking Monitoring** — Inspect vehicle counts and annotated detection frames from `live/`.
   - **Statistics** — Review parking occupancy trends and capacity comparisons.
   - **About System** — Read project information and methodology.

---

## 🔄 Data Flow

1. **Video Input** (`videos.json` or `video/{pid}.mp4`) supplies frames to OpenCV in `detector_2.py`.
2. **Inference Output** produces bounding boxes and vehicle counts for COCO classes `[2, 3, 5, 7]`.
3. **Visual Artifact** is written safely to `live/` using `.tmp.jpg` + `os.replace()`.
4. **Telemetry Payload** (`{id, count, img}`) is sent via `POST /api/counts` to `server.py`.
5. **Map Metadata** (`points.json`) is read/updated via `/api/points`.
6. **UI Rendering** in `index_2.html` combines parking metadata, counts, and live annotated images.

---

## 🚧 Current Development Status & Limitations

- **Prototype / Demonstration Stage:** Designed for academic exploration and innovation illustration.
- **No Live Campus CCTV Integration:** The system is **not** connected to UIN Jakarta's official CCTV infrastructure.
- **Demo Video Sources:** Video inputs used during development are sample/demonstration videos, not live recordings from campus parking lots.
- **Simulated Data Possible:** Certain displayed metrics may rely on demo configurations when live detection is inactive.
- **Compute Requirements:** High inference resolution (`imgsz=1920`) requires significant compute resources on CPU-only machines.
- **Storage & Security:** Uses local JSON files instead of a database and does not yet include user authentication.

### Future Development
- [ ] Integration with real-time RTSP/IP camera streams and official campus CCTV (subject to authorization).
- [ ] ROI (Region of Interest) polygon masking per parking bay to distinguish parked vs. passing vehicles.
- [ ] Database integration (PostgreSQL / SQLite / MongoDB) for historical occupancy logging.
- [ ] Performance optimization (model quantization, ONNX/TensorRT export, or configurable `imgsz`).
- [ ] Authentication and admin panel for secure parking point management.

---

## ⚠️ Note & Disclaimer

- **Local Execution Only:** This prototype is currently designed to run locally on a desktop environment and is not yet deployed online or integrated with official campus systems.
- **Proof of Concept:** This project serves as an illustrative innovation concept from our group, and we hope it can be further developed and scaled in the future.
- **Official Affiliation:** This project is an independent academic prototype and is **not** an official operational parking system of **UIN Syarif Hidayatullah Jakarta**.
- **AI Assistance:** AI tools were used to assist in brainstorming ideas and writing parts of the code.

---

## 👥 Contributors — Group S

| Name | Student ID (NIM) |
| :--- | :--- |
| Muhammad Salman Ash Shubhi | `1261450001` |
| Arvian Adnan Alim | `1261450030` |
| Nadia Aqilah Hasnah | `1261450011` |
| Bintang Apriansyah | `1261450094` |
| Zikri Ridho | `1261450100` |
| Alya Sirina Hamidah | `1261450091` |
