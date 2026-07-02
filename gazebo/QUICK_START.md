# EdgeRakshak AI - Quick Start Guide

## 🚀 Get Running in 3 Steps

### Step 1: Set Environment Variables

```bash
cd /path/to/Pothole-Detection-Assignment-By-Arunabh
export GAZEBO_MODEL_PATH=$(pwd)/gazebo/models:$GAZEBO_MODEL_PATH
```

### Step 2: Launch Gazebo

```bash
# Option A: Using ROS2 (Recommended)
cd gazebo/launch
chmod +x edgerakshak_simulation.launch.py
ros2 launch edgerakshak_simulation.launch.py

# Option B: Using bash script
chmod +x launch_edgerakshak.sh
./launch_edgerakshak.sh

# Option C: Manual
gazebo --verbose gazebo/worlds/tamil_nadu_rural_night.world
```

### Step 3: Verify Camera Feed

```bash
# New terminal
ros2 topic echo /camera/image_raw --once

# Or view with image tools
ros2 run image_tools showimage --ros-args --remap image:=/camera/image_raw
```

---

## 🎮 Control the Vehicle

```bash
# New terminal
ros2 run teleop_twist_keyboard teleop_twist_keyboard \
    --ros-args --remap cmd_vel:=/edgerakshak/cmd_vel

# Use keyboard:
# i = forward, , = backward, j = left, l = right, k = stop
```

---

## 📊 Check ROS2 Topics

```bash
# List all topics
ros2 topic list

# Key topics:
# /camera/image_raw          ← Camera feed (640x480 @ 30Hz)
# /camera/camera_info        ← Camera calibration
# /edgerakshak/cmd_vel       ← Control commands
# /edgerakshak/odom          ← Vehicle position
```

---

## 🎥 Record Dataset for YOLO Training

```bash
# Record 5 minutes of driving
ros2 bag record -o dataset_night_run1 \
    /camera/image_raw \
    /camera/camera_info \
    /edgerakshak/odom \
    --duration 300

# Extract images for labeling
ros2 bag play dataset_night_run1
# Use image extraction tool
```

---

## 🌍 World Contents

**Tamil Nadu Rural Night World includes:**

- ✅ Narrow asphalt road (3.5m × 100m)
- ✅ 6 Potholes (2 small, 2 medium, 2 large)
- ✅ 6 Palm trees + 3 bushes
- ✅ 1 Village house
- ✅ Night lighting (moon + vehicle headlights)
- ✅ Road markings (dashed white line)

**Pothole Locations:**
- Small: -35m, -15m
- Medium: -25m, +5m
- Large: +15m, +35m

---

## 🚗 Vehicle Specifications

**Simple Car Model:**
- Chassis: 2.0m × 1.0m × 0.3m
- Wheels: 4 × 0.15m radius
- Camera: Front-facing, 110° FOV
- Headlights: Dual spotlights (30m range)
- Control: Differential drive

**Camera Specs:**
- Resolution: 640 × 480
- FPS: 30
- Format: RGB8
- Position: Hood-mounted (0.8m forward, 0.4m height)

---

## 🛠️ Troubleshooting

**Problem**: Model not found  
**Fix**: `export GAZEBO_MODEL_PATH=$(pwd)/gazebo/models:$GAZEBO_MODEL_PATH`

**Problem**: Camera not publishing  
**Fix**: Wait 5-10 seconds after spawn, check `ros2 topic list`

**Problem**: Headlights not visible  
**Fix**: Gazebo GUI → View → Enable Lights

**Problem**: Car falls through ground  
**Fix**: Increase spawn Z position: `-z 0.5`

---

## 📁 File Structure

```
gazebo/
├── worlds/
│   └── tamil_nadu_rural_night.world    ← Main world file
├── models/
│   └── simple_car/
│       ├── model.sdf                    ← Vehicle definition
│       └── model.config                 ← Model metadata
├── launch/
│   ├── edgerakshak_simulation.launch.py ← ROS2 launcher
│   └── launch_edgerakshak.sh            ← Bash launcher
└── README.md                            ← Full documentation
```

---

## 🔗 ROS2 Topic Graph

```
simple_car (Gazebo Model)
    │
    ├─► /camera/image_raw       [sensor_msgs/Image]
    ├─► /camera/camera_info     [sensor_msgs/CameraInfo]
    ├─► /edgerakshak/odom       [nav_msgs/Odometry]
    │
    └─◄ /edgerakshak/cmd_vel    [geometry_msgs/Twist]
```

---

## 🎯 Next Steps

1. ✅ **Test camera**: `ros2 topic hz /camera/image_raw`
2. ✅ **Drive around**: Use teleop to explore the world
3. ✅ **Record data**: Capture images for YOLO training
4. 🔄 **Train YOLO**: Label potholes and train detector
5. 🔄 **Integrate detector**: Connect YOLO to camera feed
6. 🔄 **Add alerts**: Implement bilingual warning system

---

## 💡 Tips

- **Performance**: Lower camera resolution if simulation is slow
- **Visibility**: Drive near potholes to see them in camera view
- **Dataset**: Record multiple runs (day/night/different angles)
- **Training**: Label at least 100-200 images per class
- **Testing**: Use different lighting conditions

---

## 📞 Support

For issues or questions, refer to:
- Full README: `gazebo/README.md`
- Architecture doc: `EDGERAKSHAK_ARCHITECTURE.md`
- File structure: `EDGERAKSHAK_FILE_STRUCTURE.md`

---

**EdgeRakshak AI** - Making rural roads safer with affordable AI 🇮🇳
