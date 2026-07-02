#!/bin/bash
# EdgeRakshak AI - Full System Test Script
# Tests: Gazebo + YOLO Detector + Vehicle Controller

set -e

echo "╔════════════════════════════════════════════════════════════╗"
echo "║     EdgeRakshak AI - Full System Test                     ║"
echo "╔════════════════════════════════════════════════════════════╗"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Test 1: Check ROS2
echo -e "${YELLOW}[1/7]${NC} Checking ROS2..."
if command -v ros2 &> /dev/null; then
    echo -e "${GREEN}✓${NC} ROS2 installed"
else
    echo -e "${RED}✗${NC} ROS2 not found"
    exit 1
fi

# Test 2: Check Python dependencies
echo -e "${YELLOW}[2/7]${NC} Checking Python dependencies..."
MISSING=()

if ! python3 -c "import ultralytics" 2>/dev/null; then
    MISSING+=("ultralytics")
fi

if ! python3 -c "import cv2" 2>/dev/null; then
    MISSING+=("opencv-python")
fi

if ! python3 -c "from gtts import gTTS" 2>/dev/null; then
    MISSING+=("gtts")
fi

if ! python3 -c "import pygame" 2>/dev/null; then
    MISSING+=("pygame")
fi

if [ ${#MISSING[@]} -eq 0 ]; then
    echo -e "${GREEN}✓${NC} All dependencies installed"
else
    echo -e "${YELLOW}⚠${NC} Missing: ${MISSING[*]}"
    echo "Install with: pip install ${MISSING[*]}"
fi

# Test 3: Check Gazebo
echo -e "${YELLOW}[3/7]${NC} Checking Gazebo..."
if pgrep -x "gzserver" > /dev/null; then
    echo -e "${GREEN}✓${NC} Gazebo is running"
else
    echo -e "${YELLOW}⚠${NC} Gazebo not running"
    echo "  Start with: ros2 launch gazebo/launch/edgerakshak_simulation.launch.py"
fi

# Test 4: Check topics
echo -e "${YELLOW}[4/7]${NC} Checking ROS2 topics..."
TOPICS=$(ros2 topic list 2>/dev/null || echo "")

if echo "$TOPICS" | grep -q "/camera/image_raw"; then
    echo -e "${GREEN}✓${NC} Camera topic available"
else
    echo -e "${YELLOW}⚠${NC} Camera topic not found"
fi

if echo "$TOPICS" | grep -q "/edgerakshak/cmd_vel"; then
    echo -e "${GREEN}✓${NC} Vehicle control topic available"
else
    echo -e "${YELLOW}⚠${NC} Vehicle control topic not found"
fi

# Test 5: Test audio system
echo -e "${YELLOW}[5/7]${NC} Testing audio system..."
python3 -c "
import pygame
import os
try:
    pygame.mixer.init()
    print('✓ Audio system functional')
except Exception as e:
    print(f'⚠ Audio error: {e}')
" 2>/dev/null || echo -e "${YELLOW}⚠${NC} Audio system not available"

# Test 6: Check YOLO model
echo -e "${YELLOW}[6/7]${NC} Checking YOLO model..."
if [ -f "models/best.pt" ]; then
    echo -e "${GREEN}✓${NC} Model found: models/best.pt"
elif [ -f "edgerakshak/detection/best.pt" ]; then
    echo -e "${GREEN}✓${NC} Model found: edgerakshak/detection/best.pt"
else
    echo -e "${YELLOW}⚠${NC} No custom model found, will use YOLOv8n"
fi

# Test 7: Quick Tamil audio test
echo -e "${YELLOW}[7/7]${NC} Testing Tamil audio generation..."
python3 << 'EOF' 2>/dev/null
from gtts import gTTS
import os
import tempfile

try:
    text = "மாடு முன்னால்!"
    with tempfile.NamedTemporaryFile(suffix='.mp3', delete=True) as f:
        tts = gTTS(text=text, lang='ta', slow=False)
        tts.save(f.name)
        size = os.path.getsize(f.name)
        if size > 0:
            print("✓ Tamil TTS working (file size: {} bytes)".format(size))
        else:
            print("⚠ Tamil TTS generated empty file")
except Exception as e:
    print(f"⚠ Tamil TTS error: {e}")
EOF

echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║  System Check Complete!                                    ║"
echo "╔════════════════════════════════════════════════════════════╗"
echo ""

# Ask if user wants to run full system
echo -e "${YELLOW}Run full system test? (y/n)${NC}"
read -r response

if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
    echo ""
    echo "╔════════════════════════════════════════════════════════════╗"
    echo "║  Starting Full System                                      ║"
    echo "╔════════════════════════════════════════════════════════════╗"
    echo ""
    
    # Check if Gazebo is running
    if ! pgrep -x "gzserver" > /dev/null; then
        echo "Starting Gazebo..."
        ros2 launch gazebo/launch/edgerakshak_simulation.launch.py &
        GAZEBO_PID=$!
        sleep 10
    fi
    
    echo ""
    echo "Starting YOLO Detector..."
    cd edgerakshak/detection
    python3 edge_rakshak_detector.py &
    DETECTOR_PID=$!
    cd ../..
    
    sleep 3
    
    echo ""
    echo "Starting Vehicle Controller..."
    cd edgerakshak/navigation
    python3 vehicle_controller.py &
    CONTROLLER_PID=$!
    cd ../..
    
    echo ""
    echo "╔════════════════════════════════════════════════════════════╗"
    echo "║  Full System Running!                                      ║"
    echo "╔════════════════════════════════════════════════════════════╗"
    echo ""
    echo "Components:"
    echo "  - Gazebo Simulation"
    echo "  - YOLO Detector (PID: $DETECTOR_PID)"
    echo "  - Vehicle Controller (PID: $CONTROLLER_PID)"
    echo ""
    echo "Monitor with:"
    echo "  ros2 topic echo /adas/alert"
    echo "  ros2 topic echo /edgerakshak/cmd_vel"
    echo ""
    echo "Press Enter to stop all components..."
    read
    
    # Cleanup
    echo ""
    echo "Stopping components..."
    kill $DETECTOR_PID 2>/dev/null || true
    kill $CONTROLLER_PID 2>/dev/null || true
    if [ ! -z "$GAZEBO_PID" ]; then
        kill $GAZEBO_PID 2>/dev/null || true
    fi
    
    echo "✓ All components stopped"
else
    echo "Skipping full system test"
fi

echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║  Test Complete!                                            ║"
echo "╔════════════════════════════════════════════════════════════╗"
echo ""
echo "Manual startup:"
echo "  Terminal 1: ros2 launch gazebo/launch/edgerakshak_simulation.launch.py"
echo "  Terminal 2: ros2 run edgerakshak edge_rakshak_detector"
echo "  Terminal 3: ros2 run edgerakshak vehicle_controller"
echo ""
