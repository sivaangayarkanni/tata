#!/bin/bash
# EdgeRakshak AI - Quick Test Script for YOLO Detector

set -e

echo "╔════════════════════════════════════════════════════════════╗"
echo "║     EdgeRakshak AI - YOLO Detector Test Script            ║"
echo "╔════════════════════════════════════════════════════════════╗"
echo ""

# Check Python dependencies
echo "[1/5] Checking Python dependencies..."
if python3 -c "import ultralytics" 2>/dev/null; then
    echo "✓ Ultralytics YOLO installed"
else
    echo "✗ Ultralytics not found. Installing..."
    pip install ultralytics
fi

if python3 -c "import cv2" 2>/dev/null; then
    echo "✓ OpenCV installed"
else
    echo "✗ OpenCV not found. Installing..."
    pip install opencv-python
fi

if python3 -c "import rclpy" 2>/dev/null; then
    echo "✓ ROS2 rclpy installed"
else
    echo "✗ ROS2 rclpy not found. Please install ROS2 Humble."
    exit 1
fi

echo ""
echo "[2/5] Checking YOLO model..."
if [ -f "models/best.pt" ]; then
    echo "✓ Model found: models/best.pt"
elif [ -f "best.pt" ]; then
    echo "✓ Model found: best.pt"
else
    echo "⚠ No model found. Using YOLOv8n pretrained."
    echo "  Downloading YOLOv8n..."
    python3 -c "from ultralytics import YOLO; YOLO('yolov8n.pt')"
fi

echo ""
echo "[3/5] Checking Gazebo simulation..."
if pgrep -x "gzserver" > /dev/null; then
    echo "✓ Gazebo is running"
else
    echo "⚠ Gazebo not running. Start with:"
    echo "  ros2 launch gazebo/launch/edgerakshak_simulation.launch.py"
fi

echo ""
echo "[4/5] Checking camera topic..."
if ros2 topic list | grep -q "/camera/image_raw"; then
    echo "✓ Camera topic available"
    
    # Check if publishing
    RATE=$(timeout 3s ros2 topic hz /camera/image_raw 2>&1 | grep "average rate" || echo "not publishing")
    if [[ "$RATE" == *"average rate"* ]]; then
        echo "✓ Camera is publishing: $RATE"
    else
        echo "⚠ Camera topic exists but not publishing"
    fi
else
    echo "⚠ Camera topic not found. Start Gazebo simulation first."
fi

echo ""
echo "[5/5] Running detector..."
echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║  Starting EdgeRakshak YOLO Detector                        ║"
echo "║  Press Ctrl+C to stop                                      ║"
echo "╔════════════════════════════════════════════════════════════╗"
echo ""

# Run the detector
cd edgerakshak/detection
python3 edge_rakshak_detector.py

echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║  Test complete!                                            ║"
echo "╔════════════════════════════════════════════════════════════╗"
