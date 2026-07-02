# EdgeRakshak AI - Vehicle Controller

## Overview

`vehicle_controller.py` is an enhanced version of the original `mover.py` with:
- **YOLO detector integration** - Responds to `/adas/alert` topic
- **Bilingual audio alerts** - English + Tamil (தமிழ்)
- **Adaptive speed control** - Adjusts based on detection type and proximity
- **Priority-based responses** - Person > Cow > Pothole > Dog

---

## Features

### Original Features (Preserved)
✅ Laser scan obstacle avoidance  
✅ Position tracking with odometry  
✅ Return-to-start detection  
✅ Cumulative detection counting  
✅ Camera info integration  

### New Features (Added)
✅ **YOLO alert integration** - Subscribes to `/adas/alert`  
✅ **Bilingual audio** - English + Tamil using gTTS  
✅ **Adaptive speed** - Slows down for different objects  
✅ **Priority system** - Emergency stop for person  
✅ **Audio caching** - Pre-generated alerts for faster playback  
✅ **Alert cooldown** - Prevents alert spam  

---

## Installation

### 1. Install Audio Dependencies

```bash
pip install gtts pygame
```

### 2. Test Audio System

```python
from gtts import gTTS
import pygame

# Test Tamil
tts = gTTS(text="மாடு முன்னால்!", lang='ta')
tts.save('test_tamil.mp3')

pygame.mixer.init()
pygame.mixer.music.load('test_tamil.mp3')
pygame.mixer.music.play()
```

---

## Usage

### Method 1: Direct Python

```bash
cd EdgeRakshak-ROS2/edgerakshak/navigation
python3 vehicle_controller.py
```

### Method 2: ROS2 Run

```bash
# Build package
colcon build --packages-select edgerakshak
source install/setup.bash

# Run controller
ros2 run edgerakshak vehicle_controller
```

### Method 3: With Parameters

```bash
ros2 run edgerakshak vehicle_controller \
    --ros-args \
    -p use_audio:=true \
    -p language:=bilingual \
    -p alert_cooldown:=3.0 \
    -p max_speed:=0.5
```

---

## Complete System

Run all components together:

```bash
# Terminal 1: Gazebo Simulation
ros2 launch gazebo/launch/edgerakshak_simulation.launch.py

# Terminal 2: YOLO Detector
ros2 run edgerakshak edge_rakshak_detector

# Terminal 3: Vehicle Controller
ros2 run edgerakshak vehicle_controller

# Terminal 4: Monitor (optional)
ros2 topic echo /adas/alert
```

---

## Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `use_audio` | bool | `true` | Enable audio alerts |
| `language` | string | `bilingual` | `english`, `tamil`, or `bilingual` |
| `alert_cooldown` | float | `3.0` | Seconds between repeated alerts |
| `critical_distance` | float | `5.0` | Critical distance threshold (meters) |
| `warning_distance` | float | `15.0` | Warning distance threshold (meters) |
| `max_speed` | float | `0.5` | Maximum vehicle speed (m/s) |
| `min_speed` | float | `0.1` | Minimum vehicle speed (m/s) |

---

## Topics

### Subscribed (Input)

| Topic | Type | Description |
|-------|------|-------------|
| `/scan` | `sensor_msgs/LaserScan` | Laser scanner for obstacles |
| `/camera/camera_info` | `sensor_msgs/CameraInfo` | Camera calibration |
| `/edgerakshak/odom` | `nav_msgs/Odometry` | Vehicle position |
| `counts_over_time` | `std_msgs/Int32` | Detection counts |
| `/adas/alert` | `std_msgs/String` | **NEW!** YOLO alerts |

### Published (Output)

| Topic | Type | Description |
|-------|------|-------------|
| `/edgerakshak/cmd_vel` | `geometry_msgs/Twist` | Velocity commands |

---

## Alert Messages

### English Alerts

| Class | Message |
|-------|---------|
| cow | "Cow ahead! Slow down!" |
| dog | "Dog on road! Be careful!" |
| pothole | "Pothole detected! Slow down!" |
| person | "Pedestrian ahead! Stop immediately!" |

### Tamil Alerts (தமிழ்)

| Class | Message | Transliteration |
|-------|---------|-----------------|
| cow | மாடு முன்னால்! வேகத்தைக் குறைக்கவும்! | Māṭu muṉṉāl! Vēkattaik kuṟaikkavum! |
| dog | நாய் சாலையில்! எச்சரிக்கையாக இருங்கள்! | Nāy cālaiyil! Eccarikaiyāka iruṅkaḷ! |
| pothole | சாலை குழி கண்டறியப்பட்டது! வேகத்தைக் குறைக்கவும்! | Cālai kuḻi kaṇṭaṟiyappaṭṭatu! Vēkattaik kuṟaikkavum! |
| person | நடந்து செல்பவர் முன்னால்! உடனே நிறுத்துங்கள்! | Naṭantu celpavar muṉṉāl! Uṭaṉē niṟuttuṅkaḷ! |

---

## Speed Control Logic

### Priority-Based Response

```python
if person_detected:
    speed = 0.0  # EMERGENCY STOP
elif cow_detected and close:
    speed = min_speed * 0.5  # Very slow
elif large_pothole:
    speed = min_speed * 1.5  # Slow
elif dog_detected:
    speed = max_speed * 0.6  # Moderate slow
else:
    speed = max_speed  # Normal
```

### Distance Estimation

Using bounding box area as distance proxy:
- **Large bbox (>8000px²)** = Very close (critical)
- **Medium bbox (3000-8000px²)** = Close (warning)
- **Small bbox (<3000px²)** = Far (info)

---

## Audio System

### How It Works

1. **Alert received** from `/adas/alert` topic
2. **Text extracted** (English + Tamil)
3. **Audio generated** using gTTS (cached for reuse)
4. **Playback** using pygame.mixer
5. **Cooldown** prevents repeated alerts (3 seconds default)

### Audio Cache Location

```
~/.edgerakshak/audio_cache/
├── english_abc123.mp3
├── tamil_def456.mp3
└── ...
```

### Manual Audio Generation

```python
from gtts import gTTS

# English
tts_en = gTTS("Cow ahead! Slow down!", lang='en')
tts_en.save('cow_english.mp3')

# Tamil
tts_ta = gTTS("மாடு முன்னால்! வேகத்தைக் குறைக்கவும்!", lang='ta')
tts_ta.save('cow_tamil.mp3')
```

---

## Obstacle Avoidance

### Laser Scan Logic

```python
if min_distance < 0.55m:
    linear_velocity = 0.0  # Stop
    angular_velocity = -0.8  # Turn left
else:
    linear_velocity = current_speed  # Adaptive speed
    angular_velocity = 0.4  # Slight turn (patrol)
```

### Priority Order

1. **Physical obstacles** (laser scan) - Immediate stop
2. **Person detection** - Emergency braking
3. **Cow detection** - Significant slowdown
4. **Pothole detection** - Moderate slowdown
5. **Dog detection** - Minor slowdown

---

## Position Tracking

### Return-to-Start Detection

```python
distance_to_start = calculate_distance(current_pos, initial_pos)

if distance_to_start < 0.1m:  # Within 10cm
    print("Returned to starting position!")
    stop_vehicle()
    log_statistics()
```

---

## Integration with YOLO Detector

### Alert Flow

```
YOLO Detector                Vehicle Controller
     │                              │
     ├──► Detects cow               │
     │                              │
     ├──► Publishes to /adas/alert  │
     │    "ALERT: COW detected!     │
     │     Distance: ~12450px²"     │
     │                              │
     │                              ├──► Receives alert
     │                              │
     │                              ├──► Extracts class & size
     │                              │
     │                              ├──► Adjusts speed
     │                              │
     │                              ├──► Plays audio
     │                              │    (English + Tamil)
     │                              │
     │                              └──► Publishes cmd_vel
```

---

## Example Session

### Console Output

```
============================================================
EdgeRakshak Vehicle Controller Started!
============================================================
Audio: Enabled
Language: bilingual
Speed range: 0.1 - 0.5 m/s
============================================================

[INFO] Camera model initialized
[INFO] Alert received: ALERT: COW detected! Distance: ~12450px²
[WARN] ⚠️  COW detected! Speed adjusted to 0.05 m/s
[INFO] Created audio file: english_abc123.mp3
[INFO] Created audio file: tamil_def456.mp3

[INFO] Alert received: ALERT: Large POTHOLE detected! Size: 6780px²
[WARN] ⚠️  POTHOLE detected! Speed adjusted to 0.15 m/s

[INFO] Obstacle detected at 0.48m - Avoiding
[INFO] ============================================================
[INFO] Vehicle returned to starting position!
[INFO] Total detections: 15
[INFO] ============================================================
```

---

## Testing

### Test Audio System

```bash
# Test English
python3 -c "
from gtts import gTTS
import pygame
tts = gTTS('Cow ahead! Slow down!', lang='en')
tts.save('test_en.mp3')
pygame.mixer.init()
pygame.mixer.music.load('test_en.mp3')
pygame.mixer.music.play()
import time
time.sleep(3)
"

# Test Tamil
python3 -c "
from gtts import gTTS
import pygame
tts = gTTS('மாடு முன்னால்!', lang='ta')
tts.save('test_ta.mp3')
pygame.mixer.init()
pygame.mixer.music.load('test_ta.mp3')
pygame.mixer.music.play()
import time
time.sleep(3)
"
```

### Test Without Audio

```bash
ros2 run edgerakshak vehicle_controller \
    --ros-args -p use_audio:=false
```

### Test English Only

```bash
ros2 run edgerakshak vehicle_controller \
    --ros-args -p language:=english
```

---

## Troubleshooting

### Audio Not Working

**Problem**: No audio playback

**Solutions**:
```bash
# Install dependencies
pip install gtts pygame

# Test audio system
python3 -c "import pygame; pygame.mixer.init(); print('OK')"

# Check audio device
aplay -l  # Linux
```

### Tamil Not Displaying

**Problem**: Tamil text shows as boxes

**Solution**: Install Tamil fonts
```bash
# Ubuntu
sudo apt install fonts-lohit-taml

# Verify
fc-list | grep Tamil
```

### Speed Not Changing

**Problem**: Vehicle doesn't slow down

**Solutions**:
1. Check YOLO detector is running
2. Verify `/adas/alert` topic: `ros2 topic echo /adas/alert`
3. Check alert cooldown: `-p alert_cooldown:=1.0`

### Vehicle Stuck

**Problem**: Vehicle stops and doesn't move

**Solutions**:
1. Check laser scan: `ros2 topic echo /scan`
2. Check odometry: `ros2 topic echo /edgerakshak/odom`
3. Lower min_distance threshold

---

## Performance

### Audio Latency

| Action | Time |
|--------|------|
| First-time generation (gTTS) | ~1-2 seconds |
| Cached playback (pygame) | ~50ms |
| Bilingual playback | ~3-5 seconds total |

### Speed Adjustment

| Detection | Response Time |
|-----------|---------------|
| Alert received → Speed change | <100ms |
| YOLO detection → Vehicle slows | <200ms |

---

## Migration from Original mover.py

### What Changed

| Original | New |
|----------|-----|
| `/limo/depth_camera_link/camera_info` | `/camera/camera_info` |
| `/odom` | `/edgerakshak/odom` |
| `cmd_vel` | `/edgerakshak/cmd_vel` |
| No YOLO integration | ✅ Subscribes to `/adas/alert` |
| No audio | ✅ Bilingual audio alerts |
| Fixed speed | ✅ Adaptive speed control |

### What Stayed

✅ Laser scan obstacle avoidance  
✅ Position tracking logic  
✅ Return-to-start detection  
✅ Distance calculation  
✅ Odometry handling  

---

## Next Steps

1. ✅ Test with Gazebo + YOLO detector
2. 🔄 Fine-tune speed parameters
3. 🔄 Add more alert phrases
4. 🔄 Implement lane keeping
5. 🔄 Add emergency stop button

---

**Credits**: Enhanced from `mover.py` by Arunabh  
**Project**: EdgeRakshak AI - Rural Tamil Nadu ADAS  
**Language**: Bilingual (English + தமிழ்)
