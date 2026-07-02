# EdgeRakshak AI - High-Level Architecture

## Project Overview
**EdgeRakshak AI**: Affordable offline Edge AI ADAS (Advanced Driver Assistance System) for rural Indian roads, specifically optimized for Tamil Nadu rural conditions.

---

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    EdgeRakshak AI System                         │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌─────────────┐      ┌──────────────┐      ┌───────────────┐  │
│  │   Sensors   │─────>│ Detection    │─────>│   Decision    │  │
│  │   Layer     │      │ Engine       │      │   & Alert     │  │
│  │             │      │ (YOLO)       │      │   System      │  │
│  └─────────────┘      └──────────────┘      └───────────────┘  │
│        │                     │                       │           │
│        │                     │                       │           │
│        v                     v                       v           │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │            Navigation & Control Layer                    │   │
│  │       (Obstacle Avoidance + Path Planning)               │   │
│  └─────────────────────────────────────────────────────────┘   │
│                              │                                   │
│                              v                                   │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │         Data Logging & Analytics Layer                   │   │
│  │    (Severity Analysis, Statistics, Incident Reports)     │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

---

## Core Components

### 1. **Vehicle Configuration**
- **Vehicle Type**: Simple car / two-wheeler model
- **Camera Setup**: Front-facing RGB camera (simulating dashcam)
- **Position**: Hood-mounted or handlebar-mounted
- **Field of View**: 110-120° horizontal FOV
- **Resolution**: 640x480 (optimized for edge processing)
- **FPS**: 30 fps target

### 2. **Detection Engine (YOLO-based)**
- **Model**: Ultralytics YOLOv8n or YOLO11n (nano version for edge optimization)
- **Classes**: 
  - `cow` - Sacred/stray cattle on roads
  - `dog` - Stray dogs
  - `pothole` - Road damage
  - `person` - Pedestrians
- **Performance Target**: <40ms inference time
- **Optimization**: TensorRT / ONNX conversion for edge deployment
- **Confidence Threshold**: 0.5 (adjustable per class)

### 3. **Environment Configuration**
- **Location**: Rural Tamil Nadu roads
- **Road Type**: Narrow asphalt with cracks, unpaved sections
- **Surroundings**: Dense vegetation, occasional buildings
- **Lighting Modes**:
  - Day mode (bright sunlight)
  - Night mode (vehicle headlights only)
  - Monsoon mode (rain, wet surfaces, reduced visibility)

### 4. **Alert System**
- **Bilingual Support**: English + Tamil (தமிழ்)
- **Alert Types**:
  - Visual warnings (bounding boxes with class labels)
  - Audio alerts (text-to-speech)
  - Priority levels (Critical, Warning, Info)
- **Distance-based alerts**: Closer objects = higher priority

### 5. **Navigation & Control**
- **Obstacle Avoidance**: Laser scan / depth-based distance monitoring
- **Speed Control**: Dynamic speed adjustment based on detections
- **Emergency Braking**: Critical distance threshold
- **Path Planning**: Basic waypoint navigation

### 6. **Data Analytics**
- **Real-time Counting**: Track unique detections per class
- **Severity Analysis**: 
  - Pothole size classification (Small/Medium/Large)
  - Risk assessment based on object proximity
- **Session Logging**: GPS coordinates, timestamps, detection counts
- **Incident Reports**: Auto-generate reports for infrastructure issues

---

## Technical Specifications

### Software Stack
- **ROS2**: Humble Hawksbill
- **Python**: 3.10+
- **Deep Learning**: Ultralytics (YOLOv8n/YOLO11n)
- **Computer Vision**: OpenCV 4.x
- **Inference Optimization**: TensorRT / ONNX Runtime
- **Audio**: pyttsx3 / gTTS for bilingual TTS
- **Simulation**: Gazebo Classic or Gazebo Ignition

### Hardware Requirements (Target Edge Device)
- **Processor**: NVIDIA Jetson Nano / Raspberry Pi 4/5 + Coral TPU
- **RAM**: 4GB minimum
- **Storage**: 32GB SD card
- **Camera**: USB/CSI camera (640x480 @ 30fps)
- **Optional**: GPS module for geo-tagging

### Performance Metrics
- **Inference Time**: <40ms per frame
- **Detection Accuracy**: >85% mAP@0.5
- **FPS**: 25-30 fps end-to-end
- **Power Consumption**: <15W total system

---

## Key Features from Original Project (Retained)

✅ **From magenta_pothole.py**:
- Unique object tracking (avoid duplicate counting)
- Contour-based size calculation → Adapted to bounding box area
- Real-time publishing of detection data
- Visual display with OpenCV

✅ **From real_object_detector.py**:
- Cumulative counting mechanism
- Dynamic filtering logic
- ROS2 topic publishing architecture

✅ **From mover.py**:
- Obstacle avoidance logic
- Odometry-based position tracking
- Autonomous navigation patterns
- Return-to-start functionality

✅ **From analysis.py**:
- Severity classification system
- Alert generation based on thresholds
- Real-time data subscription pattern

---

## Modifications from Original

### Removed:
❌ LIMO robot-specific configurations
❌ Color-based detection (HSV filtering)
❌ KCF tracker (replaced by YOLO tracking)
❌ Magenta/grey color assumptions

### Added:
✅ YOLO-based multi-class detection
✅ Tamil language support
✅ Rural road environment simulation
✅ Multi-weather conditions
✅ Priority-based alert system
✅ GPS geo-tagging capability
✅ TensorRT optimization pipeline
✅ Edge device deployment configs

---

## Data Flow

```
Camera Feed (30 fps)
    │
    ├──> YOLO Detector (YOLOv8n/YOLO11n)
    │        │
    │        ├──> Detections [class, bbox, confidence]
    │        │
    │        └──> Object Tracker (BoT-SORT / ByteTrack)
    │                 │
    │                 ├──> Unique ID assignment
    │                 └──> Track persistence
    │
    ├──> Distance Estimator (from bbox size + camera model)
    │        │
    │        └──> Risk Assessment (proximity analysis)
    │
    ├──> Alert Generator
    │        │
    │        ├──> Visual Alerts (OpenCV overlay)
    │        ├──> Audio Alerts (English/Tamil TTS)
    │        └──> ROS2 Topic Publishing
    │
    ├──> Navigation Controller
    │        │
    │        ├──> Speed Adjustment
    │        ├──> Steering Control
    │        └──> Emergency Braking
    │
    └──> Data Logger
             │
             ├──> Detection Statistics
             ├──> GPS Coordinates
             ├──> Incident Reports
             └──> CSV/JSON exports
```

---

## ROS2 Topic Architecture

### Published Topics:
- `/edgerakshak/detections` - YOLO detection results
- `/edgerakshak/alerts` - Alert messages (bilingual)
- `/edgerakshak/statistics` - Real-time counting data
- `/edgerakshak/severity_analysis` - Risk assessment
- `/cmd_vel` - Vehicle velocity commands

### Subscribed Topics:
- `/camera/image_raw` - Front camera feed
- `/camera/camera_info` - Camera calibration
- `/scan` (optional) - LiDAR/ultrasonic data
- `/odom` - Vehicle odometry
- `/gps/fix` (optional) - GPS coordinates

---

## Edge Optimization Strategy

1. **Model Quantization**: INT8 quantization for 2-4x speedup
2. **TensorRT Conversion**: ONNX → TensorRT engine
3. **Input Resolution**: 640x480 or 416x416 (vs 640x640 default)
4. **Batch Size**: 1 (real-time streaming)
5. **NMS Optimization**: Fast NMS with IoU threshold 0.45
6. **Frame Skipping**: Optional 2-frame skip during low-risk scenarios
7. **Multi-threading**: Separate threads for inference, display, logging

---

## Bilingual Alert System

### English Alerts:
- "Cow ahead, slow down!"
- "Pothole detected, 15 meters"
- "Pedestrian crossing"
- "Dog on road, caution"

### Tamil Alerts (தமிழ்):
- "மாடு முன்னால், வேகத்தைக் குறைக்கவும்!"
- "சாலை குழி உள்ளது, 15 மீட்டர் தூரத்தில்"
- "நடந்து செல்பவர் கடக்கிறார்"
- "நாய் சாலையில், எச்சரிக்கை"

### Implementation:
- Pre-recorded audio files (Tamil native speaker)
- OR gTTS online generation → cached offline
- Priority queue for multiple simultaneous alerts

---

## Gazebo World Design (Rural Tamil Nadu)

### Environment Assets:
- Narrow asphalt road (3-4 meters wide)
- Road cracks and potholes (textured models)
- Dense vegetation (trees, bushes)
- Occasional buildings (village houses)
- Animated models: cows, dogs, pedestrians
- Dynamic lighting (day/night toggle)
- Weather effects (rain shader for monsoon)

### Lighting Conditions:
1. **Day Mode**: Bright sun, harsh shadows
2. **Night Mode**: Headlight illumination only (limited range)
3. **Monsoon Mode**: Overcast, wet surfaces, rain particles

---

## Development Phases

### Phase 1: Core Detection (Week 1-2)
- YOLO model training/fine-tuning
- ROS2 integration
- Basic detection node

### Phase 2: Vehicle Integration (Week 2-3)
- Car/two-wheeler model setup
- Camera configuration
- Navigation basics

### Phase 3: Environment Creation (Week 3-4)
- Gazebo world design
- Asset creation/import
- Weather/lighting modes

### Phase 4: Alert System (Week 4-5)
- Bilingual TTS
- Priority logic
- Audio integration

### Phase 5: Edge Optimization (Week 5-6)
- TensorRT conversion
- Performance tuning
- Raspberry Pi / Jetson deployment

### Phase 6: Testing & Validation (Week 6-8)
- Accuracy benchmarks
- Latency testing
- Real-world simulation scenarios

---

## Success Metrics

- ✅ <40ms inference time on edge device
- ✅ >85% detection accuracy (mAP@0.5)
- ✅ 25+ FPS end-to-end pipeline
- ✅ <2% false positive rate
- ✅ 100% offline operation
- ✅ Bilingual alert delivery <500ms
- ✅ Successful obstacle avoidance in 95% scenarios

---

## Future Enhancements

1. **Lane Detection**: Add lane keeping assistance
2. **Traffic Sign Recognition**: Speed limits, warnings
3. **Driver Drowsiness Detection**: Face/eye tracking
4. **Cloud Sync**: Optional upload of incident reports
5. **Mobile App**: Real-time monitoring dashboard
6. **Multi-Camera**: Rear/side cameras for 360° awareness
7. **Voice Control**: Tamil voice commands
8. **Emergency SOS**: Automatic accident detection + alert

---

## References & Resources

- Ultralytics YOLOv8: https://docs.ultralytics.com
- ROS2 Humble: https://docs.ros.org/en/humble/
- TensorRT: https://developer.nvidia.com/tensorrt
- Tamil TTS: gTTS Tamil support
- Gazebo: http://gazebosim.org/

---

**Project Lead**: Arunabh  
**Target Region**: Rural Tamil Nadu, India  
**Mission**: Make roads safer with affordable AI technology  
**மொழி**: Bilingual (English + தமிழ்)
