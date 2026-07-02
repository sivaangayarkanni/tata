# EdgeRakshak AI - Complete File Structure

## Project Directory Layout

```
EdgeRakshak-AI/
│
├── README.md                          # Project overview & setup guide
├── LICENSE                            # License file
├── .gitignore                         # Git ignore patterns
├── requirements.txt                   # Python dependencies
├── EDGERAKSHAK_ARCHITECTURE.md       # High-level architecture (this doc)
│
├── config/                            # Configuration files
│   ├── yolo_config.yaml              # YOLO model settings
│   ├── camera_config.yaml            # Camera calibration & settings
│   ├── vehicle_config.yaml           # Vehicle model parameters
│   ├── alert_config.yaml             # Alert thresholds & priorities
│   ├── navigation_config.yaml        # Navigation parameters
│   └── edge_optimization.yaml        # TensorRT/ONNX settings
│
├── EdgeRakshak-ROS2/                 # Main ROS2 package
│   ├── package.xml                   # ROS2 package manifest
│   ├── setup.py                      # Python package setup
│   ├── setup.cfg                     # Setup configuration
│   │
│   ├── edgerakshak/                  # Main Python module
│   │   ├── __init__.py
│   │   │
│   │   ├── detection/                # YOLO-based detection
│   │   │   ├── __init__.py
│   │   │   ├── yolo_detector.py      # Main YOLO detection node
│   │   │   ├── object_tracker.py     # Multi-object tracking (BoT-SORT)
│   │   │   ├── model_loader.py       # Load YOLO models (PT/ONNX/TRT)
│   │   │   ├── distance_estimator.py # Estimate distance from bbox
│   │   │   └── class_definitions.py  # Class names & IDs
│   │   │
│   │   ├── navigation/               # Vehicle control & navigation
│   │   │   ├── __init__.py
│   │   │   ├── vehicle_controller.py # Main navigation node (from mover.py)
│   │   │   ├── obstacle_avoidance.py # Collision avoidance logic
│   │   │   ├── speed_controller.py   # Dynamic speed adjustment
│   │   │   ├── path_planner.py       # Waypoint navigation
│   │   │   └── emergency_brake.py    # Emergency stop logic
│   │   │
│   │   ├── alerts/                   # Alert system
│   │   │   ├── __init__.py
│   │   │   ├── alert_manager.py      # Main alert coordination
│   │   │   ├── visual_alerts.py      # OpenCV overlay rendering
│   │   │   ├── audio_alerts.py       # TTS audio generation
│   │   │   ├── bilingual_tts.py      # English/Tamil text-to-speech
│   │   │   ├── priority_queue.py     # Alert priority management
│   │   │   └── alert_templates.py    # Pre-defined alert messages
│   │   │
│   │   ├── analysis/                 # Data analysis & severity
│   │   │   ├── __init__.py
│   │   │   ├── severity_analyzer.py  # Pothole/risk severity (from analysis.py)
│   │   │   ├── statistics_tracker.py # Real-time counting & stats
│   │   │   ├── risk_assessor.py      # Distance-based risk calculation
│   │   │   └── incident_logger.py    # Log critical incidents
│   │   │
│   │   ├── utils/                    # Utility functions
│   │   │   ├── __init__.py
│   │   │   ├── camera_utils.py       # Camera calibration helpers
│   │   │   ├── ros_utils.py          # ROS2 helper functions
│   │   │   ├── visualization.py      # Drawing bboxes, labels
│   │   │   ├── config_loader.py      # Load YAML configs
│   │   │   └── logger.py             # Custom logging setup
│   │   │
│   │   └── main_node.py              # Main entry point / orchestrator
│   │
│   ├── launch/                       # ROS2 launch files
│   │   ├── edgerakshak_full.launch.py       # Launch all nodes
│   │   ├── detection_only.launch.py         # Detection node only
│   │   ├── simulation.launch.py             # Gazebo + RViz + nodes
│   │   └── edge_device.launch.py            # Optimized for Jetson/RPi
│   │
│   ├── resource/                     # ROS2 resource files
│   │   └── edgerakshak
│   │
│   └── test/                         # Unit tests
│       ├── test_yolo_detector.py
│       ├── test_vehicle_controller.py
│       ├── test_alert_manager.py
│       ├── test_severity_analyzer.py
│       └── test_integration.py
│
├── models/                           # YOLO models
│   ├── README.md                     # Model documentation
│   ├── yolov8n.pt                    # YOLOv8 nano (PyTorch)
│   ├── yolov8n.onnx                  # ONNX export
│   ├── yolov8n.engine                # TensorRT engine
│   ├── yolo11n.pt                    # YOLO11 nano (optional)
│   ├── custom_trained.pt             # Fine-tuned model
│   └── class_names.txt               # Class labels (cow, dog, pothole, person)
│
├── datasets/                         # Training data (optional)
│   ├── images/
│   │   ├── train/
│   │   ├── val/
│   │   └── test/
│   ├── labels/                       # YOLO format annotations
│   │   ├── train/
│   │   ├── val/
│   │   └── test/
│   └── data.yaml                     # Dataset configuration
│
├── gazebo/                           # Gazebo simulation world
│   ├── worlds/
│   │   ├── tamil_nadu_rural_day.world      # Day mode
│   │   ├── tamil_nadu_rural_night.world    # Night mode
│   │   ├── tamil_nadu_rural_monsoon.world  # Monsoon mode
│   │   └── test_track.world                # Simple test track
│   │
│   ├── models/                       # Custom Gazebo models
│   │   ├── simple_car/               # Car vehicle model
│   │   │   ├── model.sdf
│   │   │   ├── model.config
│   │   │   └── meshes/
│   │   ├── two_wheeler/              # Two-wheeler model
│   │   │   ├── model.sdf
│   │   │   ├── model.config
│   │   │   └── meshes/
│   │   ├── tamil_cow/                # Animated cow model
│   │   ├── stray_dog/                # Animated dog model
│   │   ├── pedestrian/               # Animated person model
│   │   ├── pothole_small/
│   │   ├── pothole_medium/
│   │   ├── pothole_large/
│   │   ├── rural_vegetation/
│   │   └── village_house/
│   │
│   ├── plugins/                      # Custom Gazebo plugins
│   │   ├── camera_plugin.cpp         # Custom camera plugin
│   │   ├── weather_plugin.cpp        # Rain/fog effects
│   │   └── CMakeLists.txt
│   │
│   └── launch/
│       └── spawn_vehicle.launch.py   # Spawn vehicle in Gazebo
│
├── audio/                            # Audio alert files
│   ├── english/
│   │   ├── cow_ahead.wav
│   │   ├── dog_ahead.wav
│   │   ├── pothole_detected.wav
│   │   ├── pedestrian_crossing.wav
│   │   └── slow_down.wav
│   │
│   ├── tamil/                        # தமிழ் alerts
│   │   ├── cow_ahead_tamil.wav       # மாடு முன்னால்
│   │   ├── dog_ahead_tamil.wav       # நாய் முன்னால்
│   │   ├── pothole_detected_tamil.wav # சாலை குழி
│   │   ├── pedestrian_crossing_tamil.wav # நடந்து செல்பவர்
│   │   └── slow_down_tamil.wav       # வேகத்தைக் குறை
│   │
│   └── generate_audio.py             # Script to generate TTS audio
│
├── scripts/                          # Utility scripts
│   ├── train_yolo.py                 # Train custom YOLO model
│   ├── export_to_onnx.py             # Convert PT → ONNX
│   ├── convert_to_tensorrt.py        # Convert ONNX → TensorRT
│   ├── benchmark_model.py            # Test inference speed
│   ├── calibrate_camera.py           # Camera calibration
│   ├── generate_dataset.py           # Auto-label Gazebo screenshots
│   └── deploy_to_edge.sh             # Deploy to Jetson/RPi
│
├── docs/                             # Documentation
│   ├── setup_guide.md                # Installation instructions
│   ├── training_guide.md             # How to train custom YOLO
│   ├── deployment_guide.md           # Edge device deployment
│   ├── gazebo_world_guide.md         # Creating custom worlds
│   ├── ros2_topics.md                # ROS2 topic reference
│   ├── troubleshooting.md            # Common issues & fixes
│   └── api_reference.md              # Code API documentation
│
├── logs/                             # Log files (gitignored)
│   ├── detections/
│   ├── incidents/
│   └── performance/
│
├── results/                          # Output results
│   ├── detection_videos/             # Recorded detection videos
│   ├── statistics/                   # CSV/JSON statistics
│   ├── incident_reports/             # Auto-generated reports
│   └── performance_benchmarks/       # Inference time logs
│
└── deployment/                       # Edge deployment files
    ├── jetson_nano/
    │   ├── Dockerfile
    │   ├── setup_jetson.sh
    │   └── requirements_jetson.txt
    │
    ├── raspberry_pi/
    │   ├── Dockerfile
    │   ├── setup_rpi.sh
    │   └── requirements_rpi.txt
    │
    └── docker/
        ├── Dockerfile.dev           # Development container
        ├── Dockerfile.prod          # Production container
        └── docker-compose.yml       # Multi-container setup
```

---

## Key File Descriptions

### Core Detection Files

**`edgerakshak/detection/yolo_detector.py`**
- Main ROS2 node for YOLO-based detection
- Subscribes to camera feed
- Runs inference (YOLOv8n/YOLO11n)
- Publishes detection results
- Replaces color-based detection from original

**`edgerakshak/detection/object_tracker.py`**
- Multi-object tracking (BoT-SORT or ByteTrack)
- Assigns unique IDs to detections
- Maintains track history
- Prevents duplicate counting

**`edgerakshak/detection/distance_estimator.py`**
- Estimate distance from bounding box size
- Uses camera intrinsics (focal length, sensor size)
- Returns distance in meters
- Critical for risk assessment

---

### Navigation Files

**`edgerakshak/navigation/vehicle_controller.py`**
- Adapted from `mover.py`
- Main navigation orchestrator
- Obstacle avoidance logic
- Odometry-based position tracking
- Return-to-start functionality

**`edgerakshak/navigation/speed_controller.py`**
- Dynamic speed adjustment based on detections
- Slow down for cows, potholes, pedestrians
- Emergency braking trigger
- Smooth acceleration/deceleration

---

### Alert System Files

**`edgerakshak/alerts/alert_manager.py`**
- Coordinates all alerts
- Priority queue management
- Triggers visual + audio alerts
- Publishes to ROS2 topics

**`edgerakshak/alerts/bilingual_tts.py`**
- English + Tamil text-to-speech
- Pre-loaded audio files (fast playback)
- OR real-time gTTS generation
- Language switching logic

**`edgerakshak/alerts/visual_alerts.py`**
- Draw bounding boxes with class labels
- Distance annotations
- Severity color coding (green/yellow/red)
- OpenCV overlay rendering

---

### Analysis Files

**`edgerakshak/analysis/severity_analyzer.py`**
- Adapted from `analysis.py`
- Pothole size classification (Small/Medium/Large)
- Risk level calculation (Low/Medium/High/Critical)
- Object proximity analysis

**`edgerakshak/analysis/statistics_tracker.py`**
- Real-time counting per class
- Cumulative statistics
- Session summaries
- CSV/JSON export

---

### Configuration Files

**`config/yolo_config.yaml`**
```yaml
model:
  type: "yolov8n"  # or yolo11n
  weights: "models/yolov8n.pt"
  confidence_threshold: 0.5
  iou_threshold: 0.45
  classes: ["cow", "dog", "pothole", "person"]
  
inference:
  device: "cuda"  # or cpu
  half_precision: true  # FP16
  input_size: [640, 480]
  
optimization:
  use_tensorrt: true
  tensorrt_engine: "models/yolov8n.engine"
```

**`config/alert_config.yaml`**
```yaml
alerts:
  language: "bilingual"  # english, tamil, bilingual
  
  thresholds:
    critical_distance: 5.0  # meters
    warning_distance: 15.0
    info_distance: 30.0
  
  priorities:
    person: 1  # Highest
    cow: 2
    dog: 3
    pothole: 4
  
  audio:
    enabled: true
    volume: 0.8
    repeat_interval: 3.0  # seconds
```

---

## Launch File Example

**`launch/edgerakshak_full.launch.py`**
```python
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        # YOLO Detection Node
        Node(
            package='edgerakshak',
            executable='yolo_detector',
            name='yolo_detector',
            parameters=[{'config_file': 'config/yolo_config.yaml'}]
        ),
        
        # Vehicle Controller Node
        Node(
            package='edgerakshak',
            executable='vehicle_controller',
            name='vehicle_controller',
            parameters=[{'config_file': 'config/navigation_config.yaml'}]
        ),
        
        # Alert Manager Node
        Node(
            package='edgerakshak',
            executable='alert_manager',
            name='alert_manager',
            parameters=[{'config_file': 'config/alert_config.yaml'}]
        ),
        
        # Severity Analyzer Node
        Node(
            package='edgerakshak',
            executable='severity_analyzer',
            name='severity_analyzer'
        ),
        
        # Statistics Tracker Node
        Node(
            package='edgerakshak',
            executable='statistics_tracker',
            name='statistics_tracker'
        ),
    ])
```

---

## ROS2 Package Structure (package.xml)

```xml
<?xml version="1.0"?>
<package format="3">
  <name>edgerakshak</name>
  <version>1.0.0</version>
  <description>EdgeRakshak AI - Affordable Offline ADAS for Rural Indian Roads</description>
  <maintainer email="arunabh@edgerakshak.ai">Arunabh</maintainer>
  <license>MIT</license>

  <!-- ROS2 Dependencies -->
  <depend>rclpy</depend>
  <depend>sensor_msgs</depend>
  <depend>std_msgs</depend>
  <depend>geometry_msgs</depend>
  <depend>nav_msgs</depend>
  <depend>cv_bridge</depend>
  <depend>image_geometry</depend>
  <depend>tf2_ros</depend>
  <depend>tf2_geometry_msgs</depend>
  
  <!-- Python Dependencies -->
  <depend>python3-opencv</depend>
  <depend>python3-numpy</depend>
  <depend>python3-ultralytics</depend>
  <depend>python3-torch</depend>
  <depend>python3-onnxruntime</depend>
  
  <test_depend>ament_copyright</test_depend>
  <test_depend>ament_flake8</test_depend>
  <test_depend>ament_pep257</test_depend>
  <test_depend>python3-pytest</test_depend>

  <export>
    <build_type>ament_python</build_type>
  </export>
</package>
```

---

## Setup.py Entry Points

```python
from setuptools import setup

package_name = 'edgerakshak'

setup(
    name=package_name,
    version='1.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Arunabh',
    maintainer_email='arunabh@edgerakshak.ai',
    description='EdgeRakshak AI ADAS System',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'yolo_detector = edgerakshak.detection.yolo_detector:main',
            'vehicle_controller = edgerakshak.navigation.vehicle_controller:main',
            'alert_manager = edgerakshak.alerts.alert_manager:main',
            'severity_analyzer = edgerakshak.analysis.severity_analyzer:main',
            'statistics_tracker = edgerakshak.analysis.statistics_tracker:main',
        ],
    },
)
```

---

## Requirements.txt

```txt
# Core Dependencies
rclpy>=3.3.0
opencv-python>=4.8.0
numpy>=1.24.0
ultralytics>=8.0.0
torch>=2.0.0
torchvision>=0.15.0

# Inference Optimization
onnxruntime-gpu>=1.15.0
tensorrt>=8.6.0

# Audio/TTS
pyttsx3>=2.90
gTTS>=2.3.0
pygame>=2.5.0

# Utilities
PyYAML>=6.0
pandas>=2.0.0
matplotlib>=3.7.0
scipy>=1.10.0

# Optional (GPS, sensors)
gpsd-py3>=0.3.0
pyserial>=3.5
```

---

## Migration Path from Original Project

| Original File | New File(s) | Changes |
|--------------|-------------|---------|
| `magenta_pothole.py` | `yolo_detector.py` + `object_tracker.py` | Replace HSV color detection with YOLO |
| `real_object_detector.py` | `yolo_detector.py` | Unified YOLO detection for all classes |
| `mover.py` | `vehicle_controller.py` + `obstacle_avoidance.py` | Adapted for car/two-wheeler model |
| `analysis.py` | `severity_analyzer.py` + `risk_assessor.py` | Enhanced risk calculation |
| N/A (new) | `alert_manager.py` + `bilingual_tts.py` | New bilingual alert system |
| N/A (new) | `distance_estimator.py` | New distance estimation from bbox |

---

## Next Steps (Implementation Order)

1. ✅ **Create file structure** (this document)
2. 🔄 **Setup ROS2 package** (package.xml, setup.py)
3. 🔄 **Implement YOLO detector node**
4. 🔄 **Create vehicle model in Gazebo**
5. 🔄 **Build Tamil Nadu rural world**
6. 🔄 **Implement alert system**
7. 🔄 **Integrate navigation controller**
8. 🔄 **Add severity analysis**
9. 🔄 **Optimize for edge deployment**
10. 🔄 **Testing & validation**

---

**Ready to implement!** 🚀
