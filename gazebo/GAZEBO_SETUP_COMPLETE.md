# EdgeRakshak AI - Gazebo Setup Complete! ✅

## What Was Created

### 1. Tamil Nadu Rural Night World 🌙
**File**: `gazebo/worlds/tamil_nadu_rural_night.world`

**Features:**
- ✅ Narrow asphalt road (3.5m wide × 100m long)
- ✅ Night scene with dark ambient lighting
- ✅ Moonlight (weak directional light)
- ✅ 6 Potholes strategically placed:
  - 2 Small (0.3m radius, 0.1m deep)
  - 2 Medium (0.5m radius, 0.16m deep)
  - 2 Large (0.7m radius, 0.24m deep)
- ✅ 6 Palm trees (rural vegetation)
- ✅ 3 Bushes (dense vegetation)
- ✅ 1 Village house
- ✅ Road markings (dashed white center line)
- ✅ Realistic ground texture

**Coordinates:**
```
Potholes:
  Small:  (-35, -0.5), (-15, 0.8)
  Medium: (-25, -0.7), (5, 0.6)
  Large:  (15, -0.4), (35, 0.5)

Palm Trees: (-40, 5), (-30, -5), (-10, 6), (10, -6), (30, 5.5), (40, -5.5)
Village House: (-45, -15)
```

---

### 2. Simple Car Model 🚗
**Files**: 
- `gazebo/models/simple_car/model.sdf`
- `gazebo/models/simple_car/model.config`

**Specifications:**
- **Chassis**: 2.0m × 1.0m × 0.3m (15kg)
- **Wheels**: 4 wheels, 0.15m radius, 0.1m width (2kg each)
- **Camera**: Front-facing dashcam
  - Resolution: 640×480
  - FPS: 30
  - FOV: 110° horizontal
  - Position: (0.8, 0, 0.4) - hood-mounted
  - Topic: `/camera/image_raw`
  - Info: `/camera/camera_info`
- **Headlights**: Dual spotlights
  - Type: Spot lights
  - Range: 30 meters
  - Color: Warm white (1.0, 1.0, 0.9)
  - Angle: 0.6-1.0 radians
- **Control**: Differential drive
  - Command topic: `/edgerakshak/cmd_vel`
  - Odometry topic: `/edgerakshak/odom`
  - Max torque: 20 Nm
  - Update rate: 50 Hz

---

### 3. Two-Wheeler Model 🏍️
**Files**:
- `gazebo/models/two_wheeler/model.sdf`
- `gazebo/models/two_wheeler/model.config`

**Specifications:**
- **Body**: 1.8m × 0.4m × 0.6m (80kg)
- **Wheels**: 2 wheels, 0.3m radius (front: 3kg, rear: 4kg)
- **Camera**: Handlebar-mounted
  - Same specs as car camera
  - Position: (0.6, 0, 0.9) - handlebar height
  - Topic: `/camera/image_raw`
- **Headlight**: Single spotlight
  - Range: 25 meters
  - Narrower beam than car
- **Control**: Differential drive
  - Same topics as car
  - Wheel separation: 1.6m
  - Max torque: 30 Nm

---

### 4. Launch Files 🚀

#### A. ROS2 Launch File
**File**: `gazebo/launch/edgerakshak_simulation.launch.py`

**Features:**
- Automatic GAZEBO_MODEL_PATH setup
- Configurable arguments (gui, world, use_sim_time)
- Spawns car at origin (0, 0, 0.2)
- Includes Gazebo server + client

**Usage:**
```bash
ros2 launch edgerakshak_simulation.launch.py
ros2 launch edgerakshak_simulation.launch.py gui:=false
```

#### B. Bash Script Launcher
**File**: `gazebo/launch/launch_edgerakshak.sh`

**Features:**
- Simple standalone launcher
- Auto-sets environment variables
- Spawns vehicle after Gazebo loads
- Displays helpful commands

**Usage:**
```bash
chmod +x launch_edgerakshak.sh
./launch_edgerakshak.sh
```

---

### 5. Documentation 📚

#### A. Main README
**File**: `gazebo/README.md`

**Contents:**
- Complete feature list
- Prerequisites & installation
- 3 launch methods
- Testing procedures
- Troubleshooting guide
- Customization instructions
- Integration guide

#### B. Quick Start Guide
**File**: `gazebo/QUICK_START.md`

**Contents:**
- 3-step quick start
- Vehicle control commands
- ROS2 topic reference
- Dataset recording
- Common issues & fixes
- Next steps checklist

---

## File Structure Created

```
gazebo/
├── worlds/
│   └── tamil_nadu_rural_night.world     ✅ Created
│
├── models/
│   ├── simple_car/
│   │   ├── model.sdf                    ✅ Created
│   │   └── model.config                 ✅ Created
│   │
│   ├── two_wheeler/
│   │   ├── model.sdf                    ✅ Created
│   │   └── model.config                 ✅ Created
│   │
│   ├── pothole_small/                   (Defined in world file)
│   ├── pothole_medium/                  (Defined in world file)
│   ├── pothole_large/                   (Defined in world file)
│   └── palm_tree/                       (Defined in world file)
│
├── launch/
│   ├── edgerakshak_simulation.launch.py ✅ Created
│   └── launch_edgerakshak.sh            ✅ Created
│
├── README.md                            ✅ Created
├── QUICK_START.md                       ✅ Created
└── GAZEBO_SETUP_COMPLETE.md             ✅ This file
```

---

## How to Use

### Quick Test (3 commands)

```bash
# 1. Set model path
cd /path/to/Pothole-Detection-Assignment-By-Arunabh
export GAZEBO_MODEL_PATH=$(pwd)/gazebo/models:$GAZEBO_MODEL_PATH

# 2. Launch simulation
ros2 launch gazebo/launch/edgerakshak_simulation.launch.py

# 3. In new terminal - view camera
ros2 run image_tools showimage --ros-args --remap image:=/camera/image_raw
```

### Control the Vehicle

```bash
# New terminal
ros2 run teleop_twist_keyboard teleop_twist_keyboard \
    --ros-args --remap cmd_vel:=/edgerakshak/cmd_vel
```

**Keyboard:**
- `i` = forward
- `k` = stop
- `,` = backward
- `j` = turn left
- `l` = turn right

---

## ROS2 Topics Available

After launching, these topics are published:

```
/camera/image_raw              sensor_msgs/Image         30 Hz
/camera/camera_info            sensor_msgs/CameraInfo    30 Hz
/edgerakshak/cmd_vel           geometry_msgs/Twist       (input)
/edgerakshak/odom              nav_msgs/Odometry         50 Hz
/tf                            tf2_msgs/TFMessage        50 Hz
/tf_static                     tf2_msgs/TFMessage        (static)
/clock                         rosgraph_msgs/Clock       1000 Hz
```

---

## Camera Specifications

### Image Message Format
```
Header:
  stamp: simulation time
  frame_id: "camera_link"

height: 480
width: 640
encoding: "rgb8"
is_bigendian: false
step: 1920  (640 * 3 bytes)
data: [byte array]
```

### Camera Info Parameters
```
K (intrinsic matrix):
  [f, 0, cx]
  [0, f, cy]
  [0, 0, 1]

D (distortion): [0, 0, 0, 0, 0]  (no distortion)
width: 640
height: 480
binning_x: 1
binning_y: 1
```

---

## World Scene Details

### Lighting Conditions
- **Ambient**: Very dark (0.1, 0.1, 0.15)
- **Background**: Night sky (0.05, 0.05, 0.1)
- **Moon**: Weak directional light
- **Vehicle headlights**: Primary illumination
- **Shadows**: Enabled

### Physics Settings
- **Engine**: ODE (Open Dynamics Engine)
- **Timestep**: 1ms (0.001s)
- **Real-time factor**: 1.0
- **Update rate**: 1000 Hz
- **Gravity**: -9.81 m/s²

### Ground Properties
- **Friction (μ)**: 100 (static), 50 (dynamic)
- **Surface**: Rough terrain
- **Color**: Dark earth tones

### Road Properties
- **Friction (μ)**: 0.9 (realistic asphalt)
- **Surface**: Smooth with cracks overlay
- **Color**: Dark grey (night asphalt)

---

## Night Simulation Features

### Vehicle Headlights (Car)
- **Left headlight**: Position (0.9, 0.3, 0.1)
- **Right headlight**: Position (0.9, -0.3, 0.1)
- **Type**: Spot lights with cone projection
- **Range**: 30 meters
- **Inner angle**: 0.6 radians (~34°)
- **Outer angle**: 1.0 radians (~57°)
- **Falloff**: 1.2 (gradual dimming)

### Two-Wheeler Headlight
- **Single headlight**: Position (0.9, 0, 0)
- **Range**: 25 meters (slightly less than car)
- **Inner angle**: 0.5 radians (~29°)
- **Outer angle**: 0.9 radians (~52°)

### Visibility Range
- **With headlights**: ~25-30 meters
- **Road visibility**: Good (white markings visible)
- **Pothole detection**: Visible when within 10-15m
- **Side vegetation**: Partially visible

---

## Pothole Challenge Layout

The potholes are strategically placed to test detection at various distances:

```
Start Position (0, 0)
    │
    ├─ 35m ─► Small Pothole (left side)
    ├─ 25m ─► Medium Pothole (left side)
    ├─ 15m ─► Small Pothole (right side)
    ├─ 5m  ─► Medium Pothole (right side)
    ├─ 15m ─► Large Pothole (left side)
    └─ 35m ─► Large Pothole (right side)
```

**Detection Challenges:**
- Early detection (30m range)
- Side offset (-0.8m to +0.8m)
- Size variation (0.3m to 0.8m radius)
- Night visibility
- Camera angle (10° downward tilt)

---

## Next Integration Steps

### 1. Test Camera Feed ✅
```bash
ros2 topic echo /camera/image_raw --once
ros2 topic hz /camera/image_raw
```

### 2. Record Training Data 🔄
```bash
ros2 bag record /camera/image_raw /camera/camera_info -o pothole_dataset
```

### 3. Extract Images for Labeling 🔄
```python
# Use cv_bridge to extract frames
# Label potholes with bounding boxes
# YOLO format: class x_center y_center width height
```

### 4. Train YOLO Model 🔄
```bash
# Train YOLOv8n on custom dataset
# Classes: cow, dog, pothole, person
# Target: >85% mAP@0.5, <40ms inference
```

### 5. Integrate Detector 🔄
```python
# Subscribe to /camera/image_raw
# Run YOLO inference
# Publish detections to /edgerakshak/detections
```

### 6. Implement Vehicle Controller 🔄
```python
# Subscribe to /edgerakshak/detections
# Calculate risk based on distance
# Publish /edgerakshak/cmd_vel (slow down, stop, avoid)
```

### 7. Add Alert System 🔄
```python
# Bilingual alerts (English + Tamil)
# Visual: OpenCV overlay
# Audio: TTS warnings
```

---

## Validation Checklist

Before moving to YOLO integration, verify:

- ✅ World loads without errors
- ✅ Car/two-wheeler spawns correctly
- ✅ Camera publishes at 30 Hz
- ✅ Headlights illuminate the road
- ✅ Potholes are visible in camera view
- ✅ Vehicle responds to cmd_vel commands
- ✅ Odometry is published correctly
- ✅ Can record rosbag data
- ✅ Images are 640×480 RGB8
- ✅ Camera FOV covers road width

---

## Performance Benchmarks

### Expected Performance
- **Gazebo FPS**: 50-60 (with GUI)
- **Camera rate**: 30 Hz (stable)
- **Odometry rate**: 50 Hz
- **Physics rate**: 1000 Hz
- **Real-time factor**: ~1.0 (1× speed)

### System Requirements
- **CPU**: 4+ cores recommended
- **RAM**: 4GB minimum, 8GB recommended
- **GPU**: Optional (helps with GUI rendering)
- **Storage**: ~100MB for models + worlds

---

## Known Limitations & Future Enhancements

### Current Limitations
- ❌ No animated objects (cows, dogs, pedestrians) yet
- ❌ Static potholes (no procedural generation)
- ❌ Single weather condition (night only)
- ❌ Simple vehicle physics (not ultra-realistic)
- ❌ No traffic or multiple vehicles

### Planned Enhancements
- ✨ Add animated cow/dog/pedestrian models
- ✨ Create day mode world variant
- ✨ Add monsoon mode (rain particles, wet surfaces)
- ✨ Procedural pothole generation
- ✨ Multiple vehicle instances
- ✨ Traffic scenario testing
- ✨ GPS simulation plugin
- ✨ Lane detection markers

---

## Troubleshooting Reference

| Problem | Solution |
|---------|----------|
| Model not found | `export GAZEBO_MODEL_PATH` |
| Camera not publishing | Wait 5-10 seconds after spawn |
| Black screen | Check headlights, increase ambient light |
| Slow performance | Lower camera resolution to 320×240 |
| Car falls through | Increase spawn Z to 0.5 |
| No headlights visible | Enable lights in Gazebo GUI |
| Topics not listed | Check `ros2 daemon stop && ros2 daemon start` |

---

## Support & Documentation

- **Full README**: `gazebo/README.md`
- **Quick start**: `gazebo/QUICK_START.md`
- **Architecture**: `EDGERAKSHAK_ARCHITECTURE.md`
- **File structure**: `EDGERAKSHAK_FILE_STRUCTURE.md`

---

## Success! 🎉

You now have a complete Gazebo simulation environment for EdgeRakshak AI:

✅ **World**: Rural Tamil Nadu night scene  
✅ **Vehicle**: Simple car with camera + headlights  
✅ **Alternative**: Two-wheeler model  
✅ **Launch**: ROS2 + bash launchers  
✅ **Documentation**: Complete guides  

**Ready for YOLO integration!** 🚀

---

**EdgeRakshak AI** - Making rural roads safer with affordable AI  
**மாரியுட்டோட்டல்** - மலிவான AI மூலம் கிராமப்புற சாலைகளை பாதுகாப்பானவையாக்குதல்
