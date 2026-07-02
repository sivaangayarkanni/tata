# EdgeRakshak AI - Complete Usage Guide

## 📚 Table of Contents

1. [System Overview](#system-overview)
2. [Installation](#installation)
3. [Building the Package](#building-the-package)
4. [Running the System](#running-the-system)
5. [Configuration Options](#configuration-options)
6. [Monitoring and Debugging](#monitoring-and-debugging)
7. [Data Collection and Analysis](#data-collection-and-analysis)
8. [Customization](#customization)
9. [Performance Tuning](#performance-tuning)
10. [Troubleshooting](#troubleshooting)

---

## System Overview

**EdgeRakshak AI** is an affordable, offline Advanced Driver Assistance System (ADAS) designed for rural Tamil Nadu roads. It provides real-time detection and alerts for:

- 🐄 **Animals** (Cows, Dogs) - Common on rural roads
- 🕳️ **Potholes** - Road damage detection
- 👤 **Pedestrians** - Safety priority
- 🚗 **Obstacles** - General road hazards

### Key Features

✅ **100% Offline** - No cloud dependency  
✅ **Bilingual Alerts** - English + Tamil (தமிழ்)  
✅ **Real-time Detection** - YOLO-based (< 40ms inference)  
✅ **Risk Scoring** - Priority-based response (Person > Cow > Pothole > Dog)  
✅ **Audio Alerts** - Text-to-speech warnings  
✅ **Incident Logging** - JSON-based event recording  
✅ **Gazebo Simulation** - Test before deployment  

---

## Installation

### Prerequisites

1. **Ubuntu 22.04** (recommended)
2. **ROS2 Humble** ([installation guide](https://docs.ros.org/en/humble/Installation.html))
3. **Gazebo 11** (comes with ROS2 desktop-full)
4. **Python 3.10+**

### System Dependencies

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install ROS2 dependencies
sudo apt install -y \
    ros-humble-gazebo-ros-pkgs \
    ros-humble-cv-bridge \
    ros-humble-image-geometry \
    ros-humble-launch-ros \
    python3-pip \
    python3-opencv

# Install Python packages
pip3 install ultralytics opencv-python numpy gTTS pygame
```

### YOLO Model Setup

```bash
# Option 1: Use pre-trained YOLOv8n
cd ~/Pothole-Detection-Assignment-By-Arunabh/EdgeRakshak-ROS2
wget https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt
mv yolov8n.pt best.pt

# Option 2: Train your own model
# Place your trained model as best.pt in EdgeRakshak-ROS2/

# Option 3: Use YOLO11n (latest)
# The detector will auto-download if model not found
```

---

## Building the Package

### Clone Repository (if not already done)

```bash
cd ~
git clone https://github.com/yourusername/Pothole-Detection-Assignment-By-Arunabh.git
```

### Build EdgeRakshak Package

```bash
cd ~/Pothole-Detection-Assignment-By-Arunabh/EdgeRakshak-ROS2

# Build the package
colcon build --packages-select edgerakshak

# Source the workspace
source install/setup.bash

# Verify installation
ros2 pkg list | grep edgerakshak
```

Expected output:
```
edgerakshak
```

### Verify Executables

```bash
ros2 pkg executables edgerakshak
```

Expected output:
```
edgerakshak edge_rakshak_detector
edgerakshak severity_analyzer
edgerakshak vehicle_controller
```

---

## Running the System

### Method 1: Full System Launch (Recommended)

```bash
# Source workspace
cd ~/Pothole-Detection-Assignment-By-Arunabh/EdgeRakshak-ROS2
source install/setup.bash

# Launch everything
ros2 launch edgerakshak edgerakshak_full_system.launch.py
```

**What happens:**
- t=0s: Gazebo starts with Tamil Nadu rural world
- t=5s: Vehicle spawns on the road
- t=10s: YOLO detector starts processing camera
- t=12s: Vehicle controller starts navigation + audio
- t=13s: Severity analyzer starts risk scoring
- t=15s: System ready message displayed

### Method 2: Step-by-Step Launch

Useful for debugging individual components.

#### Terminal 1: Gazebo
```bash
export GAZEBO_MODEL_PATH=~/Pothole-Detection-Assignment-By-Arunabh/gazebo/models:$GAZEBO_MODEL_PATH
gzserver ~/Pothole-Detection-Assignment-By-Arunabh/gazebo/worlds/tamil_nadu_rural_night.world &
gzclient &
```

#### Terminal 2: Spawn Vehicle
```bash
ros2 run gazebo_ros spawn_entity.py \
    -entity edgerakshak_car \
    -file ~/Pothole-Detection-Assignment-By-Arunabh/gazebo/models/simple_car/model.sdf \
    -x 0.0 -y 0.0 -z 0.2
```

#### Terminal 3: YOLO Detector
```bash
source ~/Pothole-Detection-Assignment-By-Arunabh/EdgeRakshak-ROS2/install/setup.bash
ros2 run edgerakshak edge_rakshak_detector
```

#### Terminal 4: Vehicle Controller
```bash
source ~/Pothole-Detection-Assignment-By-Arunabh/EdgeRakshak-ROS2/install/setup.bash
ros2 run edgerakshak vehicle_controller
```

#### Terminal 5: Severity Analyzer
```bash
source ~/Pothole-Detection-Assignment-By-Arunabh/EdgeRakshak-ROS2/install/setup.bash
ros2 run edgerakshak severity_analyzer
```

---

## Configuration Options

### Launch File Parameters

All parameters can be configured via launch arguments:

#### Simulation Settings

```bash
# Use simulation time (required for Gazebo)
use_sim_time:=true  # Default: true

# Show Gazebo GUI
gui:=true  # Default: true
```

#### YOLO Detector Settings

```bash
# Model path
yolo_model:=best.pt  # Default: best.pt (relative to launch dir)
yolo_model:=/absolute/path/to/model.pt  # Absolute path

# Inference device
yolo_device:=cpu     # Default: cpu
yolo_device:=cuda    # Use GPU (if available)
yolo_device:=0       # Specific GPU ID

# Confidence threshold
yolo_confidence:=0.5  # Default: 0.5 (range: 0.0-1.0)
yolo_confidence:=0.7  # Higher = fewer false positives

# Display window
show_display:=true   # Default: true (show OpenCV window)
show_display:=false  # Headless mode
```

#### Vehicle Controller Settings

```bash
# Audio alerts
use_audio:=true      # Default: true (enable audio)
use_audio:=false     # Silent mode

# Alert language
language:=bilingual  # Default: bilingual (English + Tamil)
language:=english    # English only
language:=tamil      # Tamil only (தமிழ் மட்டும்)
```

#### Severity Analyzer Settings

```bash
# Logging
enable_logging:=true   # Default: true (save incidents to JSON)
enable_logging:=false  # Disable logging
```

### Example: Custom Configuration

```bash
ros2 launch edgerakshak edgerakshak_full_system.launch.py \
    yolo_device:=cuda \
    yolo_confidence:=0.65 \
    language:=tamil \
    use_audio:=true \
    gui:=true \
    show_display:=false
```

### Runtime Parameter Changes

```bash
# Change detector confidence (while running)
ros2 param set /edge_rakshak_detector confidence_threshold 0.7

# Disable audio
ros2 param set /vehicle_controller use_audio false

# Check current parameters
ros2 param list /edge_rakshak_detector
ros2 param get /edge_rakshak_detector confidence_threshold
```

---

## Monitoring and Debugging

### Real-time Topic Monitoring

#### View Detection Alerts
```bash
ros2 topic echo /adas/alert
```

Sample output:
```
data: 'COW detected! Size: 4523, Proximity: CLOSE'
---
data: 'POTHOLE detected! Size: 3120, Severity: MEDIUM'
---
```

#### View Risk Scores
```bash
ros2 topic echo /adas/risk_score
```

Sample output:
```
data: 90
---
data: 75
---
```

#### View Statistics
```bash
ros2 topic echo /adas/statistics
```

Sample output:
```
data: 'Session: 60.5s | person:2, cow:5, pothole:12, dog:1 | Avg Risk: 67.3'
```

#### View Camera Feed
```bash
# Check camera rate
ros2 topic hz /camera/image_raw

# View single frame
ros2 topic echo /camera/image_raw --once

# Visualize with image_view
ros2 run image_tools showimage --ros-args --remap /image:=/camera/image_raw
```

#### View Vehicle Commands
```bash
ros2 topic echo /edgerakshak/cmd_vel
```

### Node Information

```bash
# List all nodes
ros2 node list

# Get node details
ros2 node info /edge_rakshak_detector
ros2 node info /vehicle_controller
ros2 node info /severity_analyzer

# Check node resource usage
top -p $(pgrep -f edge_rakshak_detector)
```

### Performance Monitoring

#### FPS and Inference Time
The detector logs this automatically:
```
[INFO] [edge_rakshak_detector]: Frame: 100, Inference: 28.4ms, FPS: 35.2
```

#### System Resource Usage
```bash
# Monitor CPU/Memory
htop

# Monitor GPU (if using CUDA)
nvidia-smi -l 1
watch -n 1 nvidia-smi
```

### TF Tree Visualization

```bash
# Generate TF tree
ros2 run tf2_tools view_frames

# View the generated PDF
evince frames.pdf
```

### RQT Graph

```bash
# Visualize node connections
rqt_graph
```

---

## Data Collection and Analysis

### Recording Sessions

```bash
# Record all topics
ros2 bag record -a

# Record specific topics
ros2 bag record /adas/alert /adas/risk_score /camera/image_raw /edgerakshak/cmd_vel

# Record with custom name
ros2 bag record -o edgerakshak_session_$(date +%Y%m%d_%H%M%S) /adas/alert /adas/risk_score
```

### Playback Recorded Data

```bash
# Play bag file
ros2 bag play <bag_file>

# Play at half speed
ros2 bag play <bag_file> --rate 0.5

# Play in loop
ros2 bag play <bag_file> --loop
```

### Incident Logs

The severity analyzer creates JSON logs:

```bash
# View log file
cat edgerakshak_incidents.json
```

Sample log entry:
```json
{
  "timestamp": "2026-07-02T14:23:45.123456",
  "object_type": "cow",
  "size": 4523,
  "risk_score": 90,
  "priority": "high",
  "proximity": "close",
  "action_taken": "slow_down"
}
```

### Analyze Logs with Python

```python
import json
import pandas as pd

# Load log file
with open('edgerakshak_incidents.json', 'r') as f:
    data = [json.loads(line) for line in f]

# Convert to DataFrame
df = pd.DataFrame(data)

# Analysis
print(f"Total incidents: {len(df)}")
print(f"\nBy type:\n{df['object_type'].value_counts()}")
print(f"\nAverage risk: {df['risk_score'].mean():.1f}")
print(f"\nHigh priority: {len(df[df['priority'] == 'high'])}")
```

---

## Customization

### Adding New Detection Classes

1. **Train YOLO model** with new classes
2. **Update detector** class list:

```python
# edgerakshak/detection/edge_rakshak_detector.py
self.class_names = ['person', 'cow', 'dog', 'pothole', 'bicycle', 'truck']
```

3. **Update controller** priority:

```python
# edgerakshak/navigation/vehicle_controller.py
self.priority_map = {
    'person': 100,
    'truck': 95,
    'cow': 90,
    'bicycle': 85,
    # ...
}
```

4. **Update analyzer** severity:

```python
# edgerakshak/analysis/severity_analyzer.py
def _calculate_risk_score(self, obj_type, size):
    if obj_type == 'truck':
        return 95
    # ...
```

5. **Rebuild**:
```bash
colcon build --packages-select edgerakshak
```

### Custom Audio Alerts

#### Add New Tamil Phrases

```python
# edgerakshak/navigation/vehicle_controller.py
self.tamil_alerts = {
    'truck': 'லாரி முன்னால்! பக்கவாட்டில் போங்கள்!',
    'bicycle': 'சைக்கிள் முன்னால்! கவனமாக இருங்கள்!',
    # ...
}
```

#### Change Voice Speed

```python
# In vehicle_controller.py
tts = gTTS(text=alert_text, lang=lang, slow=True)  # Slower speech
```

### Custom World Modifications

```bash
# Edit world file
nano ~/Pothole-Detection-Assignment-By-Arunabh/gazebo/worlds/tamil_nadu_rural_night.world

# Add more potholes, animals, trees, etc.
# Rebuild is not needed - just relaunch
```

---

## Performance Tuning

### Optimize YOLO Inference

```bash
# Use smaller model
yolo_model:=yolov8n.pt  # Nano (fastest)
yolo_model:=yolov8s.pt  # Small
yolo_model:=yolov8m.pt  # Medium (more accurate)

# Reduce input size
# Edit edge_rakshak_detector.py
self.input_size = 320  # Default: 640, Lower = faster

# Use GPU
yolo_device:=cuda

# Export to ONNX for faster inference
yolo export model=best.pt format=onnx
# Then use: yolo_model:=best.onnx
```

### Optimize ROS2 Performance

```bash
# Use FastRTPS
export RMW_IMPLEMENTATION=rmw_fastrtps_cpp

# Increase thread priority
sudo chrt -f -p 99 $(pgrep -f edge_rakshak_detector)

# Disable unnecessary logging
export RCUTILS_CONSOLE_OUTPUT_FORMAT="[{severity}] [{name}]: {message}"
```

### Memory Optimization

```python
# In detector node
self.max_tracked_objects = 20  # Reduce if memory limited
```

---

## Troubleshooting

### Camera Not Working

**Symptom:** No detections, OpenCV window blank

**Fix:**
```bash
# Check camera topic
ros2 topic list | grep camera

# Echo camera
ros2 topic echo /camera/image_raw --once

# If no output, respawn vehicle
ros2 service call /delete_entity gazebo_msgs/srv/DeleteEntity "{name: 'edgerakshak_car'}"
# Then spawn again
```

### YOLO Model Not Found

**Symptom:** `FileNotFoundError: best.pt not found`

**Fix:**
```bash
# Download model
cd ~/Pothole-Detection-Assignment-By-Arunabh/EdgeRakshak-ROS2
wget https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt -O best.pt

# Or specify full path
ros2 launch edgerakshak edgerakshak_full_system.launch.py \
    yolo_model:=/home/user/models/best.pt
```

### Audio Not Playing

**Symptom:** No sound, errors about pygame/gTTS

**Fix:**
```bash
# Install dependencies
pip3 install --upgrade pygame gTTS

# Check audio system
speaker-test -c2 -twav

# Test pygame
python3 -c "import pygame; pygame.mixer.init(); print('OK')"

# Disable audio if persistent issues
ros2 launch edgerakshak edgerakshak_full_system.launch.py use_audio:=false
```

### Gazebo Crashes

**Symptom:** Gazebo exits unexpectedly

**Fix:**
```bash
# Kill existing instances
pkill -9 gzserver gzclient

# Clear Gazebo temp files
rm -rf ~/.gazebo/log/*

# Update Gazebo models
cd ~/.gazebo/models
wget http://models.gazebosim.org/models.tar.gz
tar -xzf models.tar.gz

# Relaunch
ros2 launch edgerakshak edgerakshak_full_system.launch.py
```

### Low FPS

**Symptom:** Inference time > 100ms, FPS < 10

**Fix:**
```bash
# Use GPU
ros2 launch edgerakshak edgerakshak_full_system.launch.py yolo_device:=cuda

# Use smaller model
yolo_model:=yolov8n.pt

# Reduce input size (edit detector node)
self.input_size = 320

# Disable display
show_display:=false
```

### Build Errors

**Symptom:** `colcon build` fails

**Fix:**
```bash
# Clean build
cd ~/Pothole-Detection-Assignment-By-Arunabh/EdgeRakshak-ROS2
rm -rf build install log

# Ensure dependencies installed
pip3 install -r requirements.txt
sudo apt install ros-humble-gazebo-ros-pkgs ros-humble-cv-bridge

# Rebuild
colcon build --packages-select edgerakshak --symlink-install

# Source
source install/setup.bash
```

---

## Advanced Usage

### Multi-Vehicle Simulation

```bash
# Launch first vehicle
ros2 launch edgerakshak edgerakshak_full_system.launch.py

# In new terminal, spawn second vehicle
ros2 run gazebo_ros spawn_entity.py \
    -entity edgerakshak_car_2 \
    -file ~/Pothole-Detection-Assignment-By-Arunabh/gazebo/models/simple_car/model.sdf \
    -x 5.0 -y 0.0 -z 0.2 \
    -robot_namespace edgerakshak_2
```

### Integration with Real Hardware

```bash
# Replace simulated camera with real camera topic
# Edit launch file or remap:
ros2 run edgerakshak edge_rakshak_detector \
    --ros-args \
    --remap /camera/image_raw:=/usb_cam/image_raw
```

### Remote Monitoring

```bash
# On vehicle (ROS_DOMAIN_ID=42)
export ROS_DOMAIN_ID=42
ros2 launch edgerakshak edgerakshak_full_system.launch.py

# On remote laptop (same network)
export ROS_DOMAIN_ID=42
ros2 topic echo /adas/alert
```

---

## Useful Scripts

### Auto-restart on Crash

```bash
#!/bin/bash
# auto_restart.sh
while true; do
    ros2 launch edgerakshak edgerakshak_full_system.launch.py
    echo "System crashed. Restarting in 5 seconds..."
    sleep 5
done
```

### Performance Benchmark

```bash
#!/bin/bash
# benchmark.sh
echo "=== EdgeRakshak Performance Benchmark ==="
ros2 topic hz /camera/image_raw &
PID1=$!
sleep 10
kill $PID1

ros2 topic hz /adas/alert &
PID2=$!
sleep 10
kill $PID2

echo "Benchmark complete!"
```

---

## Support and Resources

- **GitHub Issues**: Report bugs and feature requests
- **Documentation**: See `EDGERAKSHAK_ARCHITECTURE.md`
- **ROS2 Docs**: https://docs.ros.org/en/humble
- **YOLO Docs**: https://docs.ultralytics.com
- **Gazebo Docs**: http://gazebosim.org/tutorials

---

**EdgeRakshak AI** - வழி காப்பவர் (Road Protector)  
*Making Rural Roads Safer with Affordable AI*

**Version**: 1.0.0  
**Last Updated**: July 2, 2026
