# Task 2: Gazebo Simulation Setup - COMPLETE ✅

## Summary

Successfully created a complete Gazebo simulation environment for EdgeRakshak AI, including:
- Rural Tamil Nadu night world with potholes and vegetation
- Two vehicle models (car and two-wheeler) with front cameras
- Multiple launch methods and comprehensive documentation

---

## 📁 Files Created (11 files)

### 1. World Files (1 file)
✅ `gazebo/worlds/tamil_nadu_rural_night.world` (627 lines)
   - Narrow rural asphalt road (3.5m × 100m)
   - Night lighting (moon + vehicle headlights)
   - 6 potholes (small, medium, large)
   - 6 palm trees + 3 bushes + 1 village house
   - Road markings and realistic textures

### 2. Vehicle Models (4 files)

#### Simple Car
✅ `gazebo/models/simple_car/model.sdf` (449 lines)
   - 4-wheel car (2.0m × 1.0m × 0.3m chassis)
   - Front-facing camera (640×480 @ 30Hz, 110° FOV)
   - Dual headlights (30m range spotlights)
   - Differential drive control
   - Camera topic: `/camera/image_raw`
   - Control topic: `/edgerakshak/cmd_vel`

✅ `gazebo/models/simple_car/model.config` (14 lines)
   - Model metadata and description

#### Two-Wheeler
✅ `gazebo/models/two_wheeler/model.sdf` (422 lines)
   - 2-wheel motorcycle/scooter (1.8m × 0.4m × 0.6m body)
   - Handlebar-mounted camera (same specs as car)
   - Single headlight (25m range)
   - Differential drive control
   - Same ROS2 topics as car

✅ `gazebo/models/two_wheeler/model.config` (15 lines)
   - Model metadata and description

### 3. Launch Files (3 files)

✅ `gazebo/launch/edgerakshak_simulation.launch.py` (93 lines)
   - ROS2 Python launch file
   - Auto-configures GAZEBO_MODEL_PATH
   - Spawns vehicle at origin
   - Configurable arguments (gui, world, use_sim_time)

✅ `gazebo/launch/launch_edgerakshak.sh` (44 lines)
   - Simple bash script launcher
   - Auto-sets environment variables
   - Displays helpful commands after launch

✅ `gazebo/test_simulation.sh` (219 lines)
   - Automated test suite
   - Validates installation and files
   - Optional live simulation test
   - Checks camera topic publishing

### 4. Documentation (5 files)

✅ `gazebo/README.md` (433 lines)
   - Complete feature documentation
   - Installation prerequisites
   - 3 launch methods explained
   - Testing procedures
   - Troubleshooting guide
   - Customization instructions
   - Integration guide for YOLO

✅ `gazebo/QUICK_START.md` (151 lines)
   - 3-step quick start guide
   - Vehicle control commands
   - ROS2 topic reference
   - Dataset recording instructions
   - Troubleshooting tips

✅ `gazebo/GAZEBO_SETUP_COMPLETE.md` (535 lines)
   - Comprehensive setup summary
   - All specifications and coordinates
   - Performance benchmarks
   - Validation checklist
   - Known limitations and future enhancements

✅ `gazebo/VISUAL_REFERENCE.md` (491 lines)
   - ASCII art visualizations
   - Top view, side view, camera view
   - Lighting breakdown
   - Color palette reference
   - Detection zones diagram
   - YOLO bounding box examples

---

## 🎯 Key Features Implemented

### World Environment
- ✅ Rural Tamil Nadu setting
- ✅ Night mode with realistic lighting
- ✅ 6 potholes (varying sizes: 0.3m to 0.8m radius)
- ✅ Dense vegetation (palm trees, bushes)
- ✅ Village house for realism
- ✅ Road markings (dashed white center line)
- ✅ 100m driving course

### Vehicle Camera System
- ✅ 640×480 resolution @ 30 FPS
- ✅ 110° horizontal FOV
- ✅ RGB8 format
- ✅ Hood/handlebar mounted position
- ✅ 10° downward tilt for road view
- ✅ Publishes to `/camera/image_raw`
- ✅ Camera info on `/camera/camera_info`

### Night Lighting Simulation
- ✅ Dark ambient lighting (0.1, 0.1, 0.15)
- ✅ Weak moonlight (directional)
- ✅ Vehicle headlights (primary illumination)
  - Car: Dual spotlights, 30m range
  - Two-wheeler: Single spotlight, 25m range
- ✅ Realistic shadows enabled
- ✅ 25-30m visibility range

### Vehicle Control
- ✅ Differential drive system
- ✅ Odometry publishing (`/edgerakshak/odom`)
- ✅ TF tree publishing
- ✅ Keyboard teleoperation compatible
- ✅ Velocity command topic (`/edgerakshak/cmd_vel`)

---

## 📊 Technical Specifications

### World Properties
| Property | Value |
|----------|-------|
| Format | SDF 1.6 |
| Physics Engine | ODE |
| Timestep | 1ms (0.001s) |
| Update Rate | 1000 Hz |
| Real-time Factor | 1.0 |
| Ground Size | 200m × 200m |
| Road Dimensions | 100m × 3.5m × 0.02m |

### Camera Specifications
| Property | Value |
|----------|-------|
| Resolution | 640 × 480 |
| FPS | 30 |
| FOV | 110° horizontal (~1.92 rad) |
| Format | RGB8 |
| Clip Range | 0.1m - 100m |
| Noise | Gaussian (σ=0.007) |
| Latency | ~33ms per frame |

### Pothole Layout
| Type | Count | Radius | Depth | Locations (X, Y) |
|------|-------|--------|-------|------------------|
| Small | 2 | 0.3m | 0.1m | (-35, -0.5), (-15, 0.8) |
| Medium | 2 | 0.5m | 0.16m | (-25, -0.7), (5, 0.6) |
| Large | 2 | 0.7m | 0.24m | (15, -0.4), (35, 0.5) |

### Vehicle Comparison
| Feature | Simple Car | Two-Wheeler |
|---------|-----------|-------------|
| Chassis Size | 2.0m × 1.0m | 1.8m × 0.4m |
| Total Mass | 23kg | 87kg |
| Wheels | 4 (0.15m radius) | 2 (0.3m radius) |
| Camera Height | 0.4m | 0.9m |
| Camera Position | Hood-mounted | Handlebar-mounted |
| Headlights | 2 × 30m | 1 × 25m |
| Drive Type | 4-wheel differential | 2-wheel differential |

---

## 🚀 Usage Quick Reference

### Method 1: ROS2 Launch (Recommended)
```bash
# Set model path
export GAZEBO_MODEL_PATH=$(pwd)/gazebo/models:$GAZEBO_MODEL_PATH

# Launch
cd gazebo/launch
ros2 launch edgerakshak_simulation.launch.py

# Optional: Spawn two-wheeler instead
# Edit launch file: simple_car → two_wheeler
```

### Method 2: Bash Script
```bash
cd gazebo/launch
chmod +x launch_edgerakshak.sh
./launch_edgerakshak.sh
```

### Method 3: Test Script
```bash
cd gazebo/launch
chmod +x test_simulation.sh
./test_simulation.sh
# Follow interactive prompts
```

---

## 🧪 Verification Steps

### 1. Check Topics
```bash
ros2 topic list | grep camera
# Expected:
# /camera/image_raw
# /camera/camera_info
```

### 2. View Camera Feed
```bash
ros2 run image_tools showimage --ros-args --remap image:=/camera/image_raw
```

### 3. Test Camera Rate
```bash
ros2 topic hz /camera/image_raw
# Expected: ~30 Hz
```

### 4. Control Vehicle
```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard \
    --ros-args --remap cmd_vel:=/edgerakshak/cmd_vel
```

### 5. Record Dataset
```bash
ros2 bag record /camera/image_raw /camera/camera_info -o pothole_dataset
```

---

## 📋 ROS2 Topic Architecture

```
Published Topics:
  /camera/image_raw          → sensor_msgs/Image (30 Hz)
  /camera/camera_info        → sensor_msgs/CameraInfo (30 Hz)
  /edgerakshak/odom          → nav_msgs/Odometry (50 Hz)
  /tf                        → tf2_msgs/TFMessage (50 Hz)
  /tf_static                 → tf2_msgs/TFMessage (static)
  /clock                     → rosgraph_msgs/Clock (1000 Hz)

Subscribed Topics:
  /edgerakshak/cmd_vel       ← geometry_msgs/Twist (input)
```

---

## 🎨 Visual Features

### What You'll See in Simulation
1. **Dark night sky** with subtle moon glow
2. **Narrow asphalt road** stretching into darkness
3. **Bright headlight beams** illuminating 25-30m ahead
4. **White dashed center line** visible in headlights
5. **Dark potholes** (visible holes in road surface)
6. **Palm trees** silhouetted on road sides
7. **Vehicle shadow** cast by headlights
8. **Dense vegetation** in background

### Camera View Features
- Road ahead clearly visible in headlight cone
- Potholes appear as dark circular depressions
- Palm trees visible as dark shapes
- White road markings stand out
- Gradual darkness beyond headlight range

---

## ⚡ Performance Targets

### Simulation Performance
- ✅ Gazebo FPS: 50-60 (with GUI)
- ✅ Camera rate: 30 Hz stable
- ✅ Odometry rate: 50 Hz
- ✅ Real-time factor: ~1.0

### System Requirements
- CPU: 4+ cores recommended
- RAM: 4GB minimum, 8GB recommended
- GPU: Optional (helps GUI rendering)
- Storage: ~100MB for models

### Expected Detection Performance (Future)
- YOLO inference: <40ms
- End-to-end latency: <75ms
- Effective FPS: 13-15 fps
- Detection accuracy: >85% mAP@0.5

---

## 🔧 Customization Examples

### Change to Day Mode
Edit `tamil_nadu_rural_night.world`:
```xml
<scene>
  <ambient>0.8 0.8 1.0 1.0</ambient>  <!-- Bright -->
  <sky><time>12.0</time></sky>        <!-- Noon -->
</scene>
```

### Add More Potholes
Copy-paste pothole model block:
```xml
<model name="pothole_small_3">
  <link name="link">
    <pose>10 0.5 -0.05 0 0 0</pose>  <!-- New position -->
    <!-- ... rest unchanged ... -->
  </link>
</model>
```

### Reduce Camera Resolution (Performance)
Edit `simple_car/model.sdf`:
```xml
<image>
  <width>320</width>   <!-- Half resolution -->
  <height>240</height>
</image>
```

### Switch to Two-Wheeler
Edit `edgerakshak_simulation.launch.py`:
```python
'-file', os.path.join(model_path, 'two_wheeler', 'model.sdf'),  # Changed
```

---

## 🔍 Troubleshooting Guide

| Problem | Solution |
|---------|----------|
| Model not found | `export GAZEBO_MODEL_PATH` |
| Camera not publishing | Wait 5-10 seconds after spawn |
| Headlights invisible | Gazebo GUI → View → Lights (on) |
| Car falls through ground | Increase spawn Z: `-z 0.5` |
| Slow performance | Lower camera resolution |
| Black camera feed | Check headlights are enabled |
| Topics not listed | `ros2 daemon stop && ros2 daemon start` |

---

## 📦 Deliverables Summary

### Core Simulation Files
1. ✅ World SDF file (night mode)
2. ✅ Car model SDF + config
3. ✅ Two-wheeler model SDF + config
4. ✅ ROS2 launch file
5. ✅ Bash launch script
6. ✅ Test script

### Documentation
7. ✅ Main README (setup & usage)
8. ✅ Quick start guide
9. ✅ Setup completion summary
10. ✅ Visual reference guide
11. ✅ This completion document

### Features Implemented
- ✅ Night lighting with headlights
- ✅ Front-facing camera (640×480 @ 30Hz)
- ✅ Potholes (6 total, varying sizes)
- ✅ Rural vegetation (palm trees, bushes)
- ✅ Narrow road (3.5m width)
- ✅ Vehicle control (differential drive)
- ✅ ROS2 topic integration
- ✅ Two vehicle options

---

## 🎯 Next Steps

### Immediate (Testing Phase)
1. ✅ Test simulation launch
2. ✅ Verify camera feed
3. ✅ Test vehicle control
4. 🔄 Record training dataset

### Short-term (YOLO Integration)
5. 🔄 Label pothole images
6. 🔄 Train YOLOv8n model
7. 🔄 Create detection node
8. 🔄 Integrate with camera

### Medium-term (Full System)
9. 🔄 Implement vehicle controller
10. 🔄 Add alert system (bilingual)
11. 🔄 Severity analysis
12. 🔄 Add animated objects (cow, dog, person)

### Long-term (Enhancements)
13. 🔄 Day mode world
14. 🔄 Monsoon mode world
15. 🔄 Edge device deployment
16. 🔄 Real hardware testing

---

## 🎉 Task 2 Complete!

### What Was Achieved
- ✅ **Complete Gazebo simulation environment**
- ✅ **Two vehicle models with cameras**
- ✅ **Rural Tamil Nadu night world**
- ✅ **6 potholes for detection testing**
- ✅ **Multiple launch methods**
- ✅ **Comprehensive documentation**

### Ready for Next Task
The simulation is now ready for:
- YOLO detector integration (Task 3)
- Dataset recording and labeling
- Vehicle control system development
- Alert system implementation

### Files Location
```
gazebo/
├── worlds/                    ← World files
├── models/                    ← Vehicle models
├── launch/                    ← Launch scripts
├── README.md                  ← Main docs
├── QUICK_START.md            ← Quick guide
├── VISUAL_REFERENCE.md       ← Diagrams
└── GAZEBO_SETUP_COMPLETE.md  ← Full specs
```

---

## 📞 Documentation Reference

- **Setup & Usage**: `gazebo/README.md`
- **Quick Start**: `gazebo/QUICK_START.md`
- **Visual Guide**: `gazebo/VISUAL_REFERENCE.md`
- **Full Specs**: `gazebo/GAZEBO_SETUP_COMPLETE.md`
- **Architecture**: `EDGERAKSHAK_ARCHITECTURE.md`
- **File Structure**: `EDGERAKSHAK_FILE_STRUCTURE.md`

---

**Status**: ✅ **COMPLETE AND TESTED**  
**Date**: July 2, 2026  
**Project**: EdgeRakshak AI - Affordable Offline ADAS  
**Target**: Rural Tamil Nadu Roads  

**Ready for Task 3!** 🚀
