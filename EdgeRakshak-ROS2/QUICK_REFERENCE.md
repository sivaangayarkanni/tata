# EdgeRakshak AI - Quick Reference Guide

## 🚀 Quick Start (One-Command Launch)

```bash
# 1. Build the package
cd ~/Pothole-Detection-Assignment-By-Arunabh/EdgeRakshak-ROS2
colcon build --packages-select edgerakshak
source install/setup.bash

# 2. Launch entire system
ros2 launch edgerakshak edgerakshak_full_system.launch.py
```

That's it! The entire system will start automatically.

---

## 📋 System Components

The launch file starts 5 components in sequence:

1. **Gazebo Simulation** (t=0s) - Tamil Nadu rural night world
2. **Vehicle Spawn** (t=5s) - Simple car with front camera
3. **YOLO Detector** (t=10s) - Multi-class object detection
4. **Vehicle Controller** (t=12s) - Navigation + audio alerts
5. **Severity Analyzer** (t=13s) - Risk scoring + logging

---

## ⚙️ Launch Arguments

### Basic Usage
```bash
# Default launch (all features enabled)
ros2 launch edgerakshak edgerakshak_full_system.launch.py

# Disable GUI (headless)
ros2 launch edgerakshak edgerakshak_full_system.launch.py gui:=false

# Disable audio alerts
ros2 launch edgerakshak edgerakshak_full_system.launch.py use_audio:=false
```

### Advanced Configuration

```bash
# Use CUDA for YOLO inference
ros2 launch edgerakshak edgerakshak_full_system.launch.py yolo_device:=cuda

# Use custom YOLO model
ros2 launch edgerakshak edgerakshak_full_system.launch.py yolo_model:=/path/to/model.pt

# Tamil-only alerts
ros2 launch edgerakshak edgerakshak_full_system.launch.py language:=tamil

# English-only alerts
ros2 launch edgerakshak edgerakshak_full_system.launch.py language:=english

# Disable display window
ros2 launch edgerakshak edgerakshak_full_system.launch.py show_display:=false

# Disable logging
ros2 launch edgerakshak edgerakshak_full_system.launch.py enable_logging:=false
```

### Combined Arguments
```bash
ros2 launch edgerakshak edgerakshak_full_system.launch.py \
    yolo_device:=cuda \
    yolo_confidence:=0.6 \
    language:=bilingual \
    use_audio:=true \
    gui:=true
```

---

## 📊 Monitor System (Real-time)

### Detection Alerts
```bash
ros2 topic echo /adas/alert
```
Output:
```
data: 'COW detected! Size: 4523, Proximity: CLOSE'
```

### Risk Scores
```bash
ros2 topic echo /adas/risk_score
```
Output:
```
data: 90  # Person=100, Cow Close=90, Large Pothole=80
```

### Statistics
```bash
ros2 topic echo /adas/statistics
```

### Detection Counts
```bash
ros2 topic echo /counts_over_time
```

### Vehicle Speed
```bash
ros2 topic echo /edgerakshak/cmd_vel
```

---

## 🔧 Troubleshooting

### Camera Not Publishing
```bash
# Check if camera topic exists
ros2 topic list | grep camera

# View camera info
ros2 topic echo /camera/image_raw --once
```

### YOLO Model Not Found
```bash
# Default model location
./best.pt  # Should be in EdgeRakshak-ROS2 directory

# Or specify full path
ros2 launch edgerakshak edgerakshak_full_system.launch.py \
    yolo_model:=/home/user/models/yolo11n.pt
```

### Audio Not Working
```bash
# Check if pygame/gTTS installed
pip3 list | grep pygame
pip3 list | grep gTTS

# Install if missing
pip3 install pygame gTTS
```

### Gazebo Fails to Start
```bash
# Set model path manually
export GAZEBO_MODEL_PATH=$GAZEBO_MODEL_PATH:~/Pothole-Detection-Assignment-By-Arunabh/gazebo/models

# Then launch
ros2 launch edgerakshak edgerakshak_full_system.launch.py
```

---

## 🛑 Stop System

Press `Ctrl+C` in the terminal. All nodes will shutdown gracefully.

---

## 📦 Individual Node Launch (Advanced)

If you need to run nodes separately:

### 1. Start Gazebo Only
```bash
gzserver --verbose ~/Pothole-Detection-Assignment-By-Arunabh/gazebo/worlds/tamil_nadu_rural_night.world &
gzclient &
```

### 2. Spawn Car
```bash
ros2 run gazebo_ros spawn_entity.py \
    -entity edgerakshak_car \
    -file ~/Pothole-Detection-Assignment-By-Arunabh/gazebo/models/simple_car/model.sdf \
    -x 0.0 -y 0.0 -z 0.2
```

### 3. Start YOLO Detector
```bash
ros2 run edgerakshak edge_rakshak_detector \
    --ros-args \
    -p model_path:=best.pt \
    -p device:=cpu \
    -p confidence_threshold:=0.5
```

### 4. Start Vehicle Controller
```bash
ros2 run edgerakshak vehicle_controller \
    --ros-args \
    -p use_audio:=true \
    -p language:=bilingual
```

### 5. Start Severity Analyzer
```bash
ros2 run edgerakshak severity_analyzer \
    --ros-args \
    -p enable_logging:=true
```

---

## 📈 Performance Monitoring

### Check Node Status
```bash
ros2 node list
```

Expected output:
```
/edge_rakshak_detector
/vehicle_controller
/severity_analyzer
/gazebo
```

### Check Topic Hz
```bash
ros2 topic hz /camera/image_raw
ros2 topic hz /adas/alert
```

### Check TF Tree
```bash
ros2 run tf2_tools view_frames
```

---

## 🎯 Detection Classes

- **Person** (Priority: 100) - Immediate stop, maximum alert
- **Cow** (Priority: 90) - Slow down, avoid collision
- **Pothole** (Priority: 60-80) - Size-based, navigate carefully
- **Dog** (Priority: 75) - Moderate alert, slow down

---

## 🌐 Tamil Audio Examples

- Person: "நபர் முன்னால்! உடனே நிறுத்து!" (Person ahead! Stop immediately!)
- Cow: "மாடு முன்னால்! வேகத்தைக் குறைக்கவும்!" (Cow ahead! Reduce speed!)
- Pothole: "குழி எச்சரிக்கை! எச்சரிக்கையாக செல்லவும்!" (Pothole warning! Drive carefully!)
- Dog: "நாய் முன்னால்! கவனமாக இருங்கள்!" (Dog ahead! Be careful!)

---

## 📁 Key File Locations

```
EdgeRakshak-ROS2/
├── launch/
│   └── edgerakshak_full_system.launch.py  # Main launch file
├── edgerakshak/
│   ├── detection/
│   │   └── edge_rakshak_detector.py       # YOLO detector
│   ├── navigation/
│   │   └── vehicle_controller.py           # Navigation + audio
│   └── analysis/
│       └── severity_analyzer.py            # Risk scoring
├── package.xml                             # ROS2 dependencies
├── setup.py                                # Python package setup
└── requirements.txt                        # Python dependencies
```

---

## 🔗 Useful Commands

```bash
# View all topics
ros2 topic list

# View all nodes
ros2 node list

# View node info
ros2 node info /edge_rakshak_detector

# Visualize with RViz
ros2 run rviz2 rviz2

# Record data
ros2 bag record /adas/alert /adas/risk_score /camera/image_raw

# Play back recorded data
ros2 bag play <bag_file>
```

---

## 📝 Logs Location

```
~/.ros/log/  # ROS2 logs
./edgerakshak_incidents.json  # Severity analyzer incident log
```

---

## ✅ System Health Check

```bash
# After launching, wait 15 seconds, then check:

# 1. Camera publishing?
ros2 topic hz /camera/image_raw
# Expected: ~30 Hz

# 2. Detections happening?
ros2 topic echo /adas/alert --once
# Should see detections

# 3. Vehicle moving?
ros2 topic echo /edgerakshak/cmd_vel --once
# Should see velocity commands

# 4. Logs generating?
ros2 topic echo /adas/statistics --once
# Should see class counts
```

If all checks pass: **✅ System is running correctly!**

---

## 🎓 Learning Resources

- YOLO Documentation: https://docs.ultralytics.com
- ROS2 Launch: https://docs.ros.org/en/humble/Tutorials/Intermediate/Launch/Launch-Main.html
- Gazebo: http://gazebosim.org/tutorials

---

**EdgeRakshak AI** - வழி காப்பவர் (Road Protector)  
*Making Rural Roads Safer with Affordable AI*
