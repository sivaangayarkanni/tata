# EdgeRakshak AI - Gazebo Simulation

This directory contains the Gazebo world, vehicle models, and launch files for the EdgeRakshak AI ADAS simulation.

## Contents

```
gazebo/
├── worlds/
│   └── tamil_nadu_rural_night.world    # Rural Tamil Nadu night scene
├── models/
│   ├── simple_car/                     # Car model with front camera
│   │   ├── model.sdf
│   │   └── model.config
│   ├── pothole_small/                  # Pothole models (in world)
│   ├── pothole_medium/
│   ├── pothole_large/
│   └── palm_tree/                      # Vegetation models (in world)
├── launch/
│   ├── edgerakshak_simulation.launch.py  # ROS2 launch file
│   └── launch_edgerakshak.sh             # Bash script launcher
└── README.md                           # This file
```

---

## Features

### Tamil Nadu Rural Night World

- **Environment**: Narrow rural asphalt road (3.5m wide, 100m long)
- **Lighting**: Night scene with moonlight + vehicle headlights
- **Obstacles**: 6 potholes (2 small, 2 medium, 2 large)
- **Vegetation**: 6 palm trees + 3 bushes
- **Structure**: 1 village house
- **Road markings**: Dashed white center line

### Simple Car Model

- **Dimensions**: 2.0m × 1.0m × 0.3m chassis
- **Wheels**: 4 wheels (0.15m radius)
- **Camera**: Front-facing dashcam (640×480 @ 30fps)
  - **FOV**: 110° horizontal
  - **Topic**: `/camera/image_raw`
  - **Info**: `/camera/camera_info`
- **Headlights**: Dual spotlights for night illumination
- **Control**: Differential drive
  - **Topic**: `/edgerakshak/cmd_vel`
  - **Odometry**: `/edgerakshak/odom`

---

## Prerequisites

### Required Software

1. **ROS2 Humble** (or compatible version)
2. **Gazebo 11** (Classic) or **Gazebo Ignition**
3. **gazebo_ros_pkgs** - ROS2-Gazebo integration

### Installation (Ubuntu 22.04)

```bash
# Install ROS2 Humble (if not already installed)
sudo apt update
sudo apt install ros-humble-desktop

# Install Gazebo
sudo apt install gazebo
sudo apt install ros-humble-gazebo-ros-pkgs

# Install additional tools
sudo apt install ros-humble-teleop-twist-keyboard
sudo apt install ros-humble-image-tools
```

---

## Usage

### Method 1: Using ROS2 Launch File

```bash
# Navigate to the launch directory
cd gazebo/launch

# Make the launch file executable
chmod +x edgerakshak_simulation.launch.py

# Launch using ros2
ros2 launch edgerakshak_simulation.launch.py
```

**Optional arguments:**
```bash
# Launch without GUI (headless)
ros2 launch edgerakshak_simulation.launch.py gui:=false

# Use a different world file
ros2 launch edgerakshak_simulation.launch.py world:=/path/to/your/world.world
```

### Method 2: Using Bash Script

```bash
# Navigate to the launch directory
cd gazebo/launch

# Make the script executable
chmod +x launch_edgerakshak.sh

# Run the script
./launch_edgerakshak.sh
```

### Method 3: Manual Launch

```bash
# Set model path
export GAZEBO_MODEL_PATH=/path/to/gazebo/models:$GAZEBO_MODEL_PATH

# Launch Gazebo with world
gazebo --verbose gazebo/worlds/tamil_nadu_rural_night.world
```

Then in another terminal:
```bash
# Spawn the car
gz model --spawn-file=gazebo/models/simple_car/model.sdf \
         --model-name=simple_car \
         -x 0 -y 0 -z 0.2 -Y 0
```

---

## Testing the Simulation

### 1. View Camera Feed

```bash
# Terminal 1: Launch simulation
ros2 launch edgerakshak_simulation.launch.py

# Terminal 2: View camera output
ros2 run image_tools showimage --ros-args --remap image:=/camera/image_raw
```

Or use RViz:
```bash
rviz2
# Add -> Image -> Topic: /camera/image_raw
```

### 2. Control the Vehicle

```bash
# Terminal 1: Launch simulation
ros2 launch edgerakshak_simulation.launch.py

# Terminal 2: Keyboard teleoperation
ros2 run teleop_twist_keyboard teleop_twist_keyboard \
    --ros-args --remap cmd_vel:=/edgerakshak/cmd_vel
```

**Keyboard controls:**
- `i` - Move forward
- `k` - Stop
- `,` - Move backward
- `j` - Turn left
- `l` - Turn right
- `q/z` - Increase/decrease speed

### 3. Check ROS2 Topics

```bash
# List all available topics
ros2 topic list

# Expected topics:
# /camera/image_raw          - Camera RGB feed
# /camera/camera_info        - Camera calibration
# /edgerakshak/cmd_vel       - Velocity commands
# /edgerakshak/odom          - Odometry data
# /clock                     - Simulation time
# /tf                        - Transform tree
```

### 4. Echo Camera Data

```bash
# Check camera info
ros2 topic echo /camera/camera_info

# Check image dimensions
ros2 topic hz /camera/image_raw
```

### 5. Record Data (for YOLO training)

```bash
# Record camera feed for dataset creation
ros2 bag record /camera/image_raw /camera/camera_info -o edgerakshak_dataset
```

---

## Troubleshooting

### Issue: Gazebo doesn't find the car model

**Solution**: Set the GAZEBO_MODEL_PATH environment variable
```bash
export GAZEBO_MODEL_PATH=/full/path/to/gazebo/models:$GAZEBO_MODEL_PATH
```

### Issue: Camera not publishing

**Solution**: Check if gazebo_ros_camera plugin is loaded
```bash
# Check topics
ros2 topic list | grep camera

# Check Gazebo logs
gazebo --verbose
```

### Issue: Headlights not visible

**Solution**: The lights are embedded in the SDF. Ensure you're viewing in night mode. If still not visible:
- Check Gazebo GUI -> View -> Lights (toggle on)
- Verify the world ambient lighting is dark

### Issue: Car falls through the ground

**Solution**: Increase spawn height or check collision geometries
```bash
gz model --spawn-file=model.sdf --model-name=simple_car -z 0.5
```

### Issue: Poor simulation performance

**Solution**:
- Reduce camera resolution in `model.sdf` (e.g., 320x240)
- Lower physics update rate in world file
- Run headless: `gui:=false`

---

## Customization

### Change Camera Resolution

Edit `gazebo/models/simple_car/model.sdf`:
```xml
<image>
  <width>640</width>  <!-- Change to 320 for faster -->
  <height>480</height> <!-- Change to 240 for faster -->
  <format>R8G8B8</format>
</image>
```

### Adjust Headlight Brightness

Edit `gazebo/models/simple_car/model.sdf`:
```xml
<light name="left_headlight" type="spot">
  <diffuse>1.0 1.0 0.9 1</diffuse>  <!-- Increase values for brighter -->
  <attenuation>
    <range>30</range>  <!-- Increase for longer range -->
  </attenuation>
</light>
```

### Add More Potholes

Edit `gazebo/worlds/tamil_nadu_rural_night.world` and copy-paste a pothole model:
```xml
<model name="pothole_small_3">
  <static>true</static>
  <link name="link">
    <pose>10 0.5 -0.05 0 0 0</pose>  <!-- Change X, Y position -->
    <!-- ... rest of the model ... -->
  </link>
</model>
```

### Switch to Day Mode

Change lighting in world file:
```xml
<scene>
  <ambient>0.8 0.8 1.0 1.0</ambient>  <!-- Brighter -->
  <background>0.7 0.8 1.0 1.0</background>
  <sky>
    <time>12.0</time>  <!-- Noon -->
  </sky>
</scene>

<light type="directional" name="sun">
  <diffuse>0.9 0.9 0.9 1</diffuse>  <!-- Bright sunlight -->
</light>
```

---

## Integration with EdgeRakshak AI

Once the simulation is running, you can integrate with EdgeRakshak detection nodes:

```bash
# Terminal 1: Launch Gazebo
ros2 launch edgerakshak_simulation.launch.py

# Terminal 2: Launch YOLO detector (when implemented)
ros2 run edgerakshak yolo_detector

# Terminal 3: Launch vehicle controller
ros2 run edgerakshak vehicle_controller

# Terminal 4: Launch alert system
ros2 run edgerakshak alert_manager
```

---

## Next Steps

1. **Test the simulation**: Verify camera feed and vehicle control
2. **Collect training data**: Use ros2 bag to record frames for YOLO training
3. **Add animated models**: Cows, dogs, pedestrians (requires additional modeling)
4. **Create day/monsoon variants**: Copy world file and modify lighting/effects
5. **Integrate YOLO detector**: Subscribe to `/camera/image_raw` and publish detections

---

## File Specifications

### World File
- **Format**: SDF 1.6
- **Physics**: ODE with 1ms timestep
- **Size**: 200m × 200m ground plane
- **Road**: 100m × 3.5m asphalt

### Car Model
- **Format**: SDF 1.6
- **Mass**: 15kg chassis + 2kg per wheel
- **Drive**: Differential drive (4-wheel)
- **Camera**: 30Hz RGB (640×480)
- **Frame names**: `chassis`, `camera_link`

---

## Credits

**Project**: EdgeRakshak AI  
**Author**: Arunabh  
**Purpose**: Affordable Offline ADAS for Rural Indian Roads  
**Target Region**: Tamil Nadu, India  

---

## License

See main project LICENSE file.
