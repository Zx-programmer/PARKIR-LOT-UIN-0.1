# PARKIR-LOT-UIN-0.1

> **A Computer Vision and YOLO11s-based prototype for monitoring, detecting, and estimating parking availability across the UIN Syarif Hidayatullah Jakarta campus.**

![Python](https://img.shields.io/badge/Python-3.x-blue?logo=python&logoColor=white)
![YOLO](https://img.shields.io/badge/YOLO-11s-00FFFF?logo=yolo&logoColor=black)
![OpenCV](https://img.shields.io/badge/OpenCV-Video%20Processing-green?logo=opencv&logoColor=white)
![Status](https://img.shields.io/badge/Status-Prototype%20%2F%20Demo-orange)

---

## 📖 Project Overview

Finding an available parking spot during peak academic hours at **UIN Syarif Hidayatullah Jakarta (Campus I – Ciputat)** can be time-consuming and inefficient. Manual monitoring does not scale well across multiple parking zones.

**SMART PARKING UIN JAKARTA** is a prototype system designed to explore how **Computer Vision** and **Object Detection (YOLO11s)** can automate vehicle counting and present parking occupancy insights through an interactive web dashboard.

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


This project can only be run locally via your desktop. This project is only an illustration of the innovation from our group. We hope it can be developed further.

We are assisted by AI in developing ideas and writing code.

## Group S 
- Muhammad Salman Ash Shubhi (1261450001)
- Arvian Adnan Alim (1261450030)
- Nadia Aqilah Hasnah (1261450011)
- Bintang Apriansyah (1261450094)
- Zikri Ridho (1261450100)
- Alya Sirina Hamidah (1261450091)