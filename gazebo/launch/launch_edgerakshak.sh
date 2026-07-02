#!/bin/bash
# EdgeRakshak AI - Simple Launch Script for Gazebo Simulation

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
GAZEBO_DIR="$(dirname "$SCRIPT_DIR")"

# Set Gazebo model path
export GAZEBO_MODEL_PATH=$GAZEBO_DIR/models:$GAZEBO_MODEL_PATH

# World file path
WORLD_FILE=$GAZEBO_DIR/worlds/tamil_nadu_rural_night.world

# Car model path
CAR_MODEL=$GAZEBO_DIR/models/simple_car/model.sdf

echo "================================================"
echo "  EdgeRakshak AI - Gazebo Simulation Launcher"
echo "================================================"
echo ""
echo "World: Tamil Nadu Rural Night"
echo "Vehicle: Simple Car with Front Camera"
echo "Camera Topic: /camera/image_raw"
echo "Control Topic: /edgerakshak/cmd_vel"
echo ""
echo "Starting Gazebo..."
echo "================================================"

# Launch Gazebo with the world
gazebo --verbose $WORLD_FILE &

# Wait for Gazebo to start
sleep 5

# Spawn the car model
echo ""
echo "Spawning vehicle..."
gz model --spawn-file=$CAR_MODEL --model-name=simple_car -x 0 -y 0 -z 0.2 -Y 0

echo ""
echo "================================================"
echo "Simulation ready!"
echo ""
echo "To view camera feed:"
echo "  ros2 run image_tools showimage --ros-args --remap image:=/camera/image_raw"
echo ""
echo "To control the car:"
echo "  ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args --remap cmd_vel:=/edgerakshak/cmd_vel"
echo ""
echo "================================================"
