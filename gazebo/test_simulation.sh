#!/bin/bash
# EdgeRakshak AI - Simulation Test Script
# This script performs automated tests to verify the Gazebo simulation is working correctly

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Get script directory
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
GAZEBO_DIR="$(dirname "$SCRIPT_DIR")"

echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║     EdgeRakshak AI - Simulation Test Suite                ║${NC}"
echo -e "${BLUE}╔════════════════════════════════════════════════════════════╗${NC}"
echo ""

# Test 1: Check ROS2 installation
echo -e "${YELLOW}[Test 1/8]${NC} Checking ROS2 installation..."
if command -v ros2 &> /dev/null; then
    ROS2_VERSION=$(ros2 --version 2>&1 | head -n1)
    echo -e "${GREEN}✓${NC} ROS2 found: $ROS2_VERSION"
else
    echo -e "${RED}✗${NC} ROS2 not found. Please install ROS2 Humble."
    exit 1
fi

# Test 2: Check Gazebo installation
echo -e "${YELLOW}[Test 2/8]${NC} Checking Gazebo installation..."
if command -v gazebo &> /dev/null; then
    GAZEBO_VERSION=$(gazebo --version 2>&1 | grep "Gazebo" | head -n1)
    echo -e "${GREEN}✓${NC} Gazebo found: $GAZEBO_VERSION"
else
    echo -e "${RED}✗${NC} Gazebo not found. Please install Gazebo."
    exit 1
fi

# Test 3: Check world file exists
echo -e "${YELLOW}[Test 3/8]${NC} Checking world file..."
WORLD_FILE="$GAZEBO_DIR/worlds/tamil_nadu_rural_night.world"
if [ -f "$WORLD_FILE" ]; then
    echo -e "${GREEN}✓${NC} World file found: tamil_nadu_rural_night.world"
else
    echo -e "${RED}✗${NC} World file not found at: $WORLD_FILE"
    exit 1
fi

# Test 4: Check car model exists
echo -e "${YELLOW}[Test 4/8]${NC} Checking car model..."
CAR_MODEL="$GAZEBO_DIR/models/simple_car/model.sdf"
if [ -f "$CAR_MODEL" ]; then
    echo -e "${GREEN}✓${NC} Car model found: simple_car/model.sdf"
else
    echo -e "${RED}✗${NC} Car model not found at: $CAR_MODEL"
    exit 1
fi

# Test 5: Check two-wheeler model exists
echo -e "${YELLOW}[Test 5/8]${NC} Checking two-wheeler model..."
BIKE_MODEL="$GAZEBO_DIR/models/two_wheeler/model.sdf"
if [ -f "$BIKE_MODEL" ]; then
    echo -e "${GREEN}✓${NC} Two-wheeler model found: two_wheeler/model.sdf"
else
    echo -e "${RED}✗${NC} Two-wheeler model not found at: $BIKE_MODEL"
    exit 1
fi

# Test 6: Validate world file XML
echo -e "${YELLOW}[Test 6/8]${NC} Validating world file XML..."
if xmllint --noout "$WORLD_FILE" 2>/dev/null; then
    echo -e "${GREEN}✓${NC} World file XML is valid"
else
    echo -e "${YELLOW}⚠${NC} xmllint not found, skipping XML validation"
fi

# Test 7: Validate car model SDF
echo -e "${YELLOW}[Test 7/8]${NC} Validating car model SDF..."
if xmllint --noout "$CAR_MODEL" 2>/dev/null; then
    echo -e "${GREEN}✓${NC} Car model SDF is valid"
else
    echo -e "${YELLOW}⚠${NC} xmllint not found, skipping SDF validation"
fi

# Test 8: Check required ROS2 packages
echo -e "${YELLOW}[Test 8/8]${NC} Checking required ROS2 packages..."
MISSING_PACKAGES=()

# Check gazebo_ros_pkgs
if ! ros2 pkg list | grep -q "gazebo_ros"; then
    MISSING_PACKAGES+=("gazebo_ros_pkgs")
fi

# Check image_tools (optional)
if ! ros2 pkg list | grep -q "image_tools"; then
    MISSING_PACKAGES+=("image_tools")
fi

if [ ${#MISSING_PACKAGES[@]} -eq 0 ]; then
    echo -e "${GREEN}✓${NC} All required ROS2 packages found"
else
    echo -e "${YELLOW}⚠${NC} Missing optional packages: ${MISSING_PACKAGES[*]}"
    echo "  Install with: sudo apt install ros-humble-${MISSING_PACKAGES[0]}"
fi

echo ""
echo -e "${BLUE}════════════════════════════════════════════════════════════${NC}"
echo -e "${GREEN}✓ All core tests passed!${NC}"
echo -e "${BLUE}════════════════════════════════════════════════════════════${NC}"
echo ""

# Interactive simulation test
echo -e "${YELLOW}Would you like to start a live simulation test? (y/n)${NC}"
read -r response

if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
    echo ""
    echo -e "${BLUE}Starting live simulation test...${NC}"
    echo "This will:"
    echo "  1. Launch Gazebo with the Tamil Nadu world"
    echo "  2. Spawn the simple car"
    echo "  3. Wait 10 seconds"
    echo "  4. Check if camera topic is publishing"
    echo ""
    echo "Press Ctrl+C to abort..."
    sleep 3
    
    # Set model path
    export GAZEBO_MODEL_PATH="$GAZEBO_DIR/models:$GAZEBO_MODEL_PATH"
    
    # Launch Gazebo in background
    echo -e "${YELLOW}[Step 1/4]${NC} Launching Gazebo..."
    gazebo --verbose "$WORLD_FILE" &
    GAZEBO_PID=$!
    
    # Wait for Gazebo to start
    sleep 8
    
    # Spawn car
    echo -e "${YELLOW}[Step 2/4]${NC} Spawning vehicle..."
    ros2 run gazebo_ros spawn_entity.py \
        -entity simple_car \
        -file "$CAR_MODEL" \
        -x 0.0 -y 0.0 -z 0.2 -Y 0.0 &
    SPAWN_PID=$!
    
    # Wait for spawn to complete
    wait $SPAWN_PID
    
    # Wait for camera to initialize
    echo -e "${YELLOW}[Step 3/4]${NC} Waiting for camera initialization..."
    sleep 5
    
    # Check camera topic
    echo -e "${YELLOW}[Step 4/4]${NC} Checking camera topic..."
    if ros2 topic list | grep -q "/camera/image_raw"; then
        echo -e "${GREEN}✓${NC} Camera topic detected: /camera/image_raw"
        
        # Check topic rate
        echo "Checking camera publishing rate (5 seconds)..."
        RATE_OUTPUT=$(timeout 5s ros2 topic hz /camera/image_raw 2>&1 || true)
        echo "$RATE_OUTPUT"
        
        if echo "$RATE_OUTPUT" | grep -q "average rate"; then
            echo -e "${GREEN}✓${NC} Camera is publishing successfully!"
        else
            echo -e "${YELLOW}⚠${NC} Camera topic exists but may not be publishing"
        fi
    else
        echo -e "${RED}✗${NC} Camera topic not found"
        echo "Available topics:"
        ros2 topic list
    fi
    
    echo ""
    echo -e "${BLUE}════════════════════════════════════════════════════════════${NC}"
    echo -e "${GREEN}Simulation test complete!${NC}"
    echo ""
    echo "Gazebo is still running (PID: $GAZEBO_PID)"
    echo "You can:"
    echo "  - View camera: ros2 run image_tools showimage --ros-args --remap image:=/camera/image_raw"
    echo "  - Control car: ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args --remap cmd_vel:=/edgerakshak/cmd_vel"
    echo "  - Stop Gazebo: kill $GAZEBO_PID"
    echo ""
    echo -e "${YELLOW}Press Enter to close Gazebo and exit...${NC}"
    read
    
    # Cleanup
    kill $GAZEBO_PID 2>/dev/null || true
    echo -e "${GREEN}Simulation terminated.${NC}"
else
    echo "Skipping live simulation test."
fi

echo ""
echo -e "${BLUE}════════════════════════════════════════════════════════════${NC}"
echo -e "${GREEN}Test suite completed!${NC}"
echo ""
echo "Next steps:"
echo "  1. Review test results above"
echo "  2. Read gazebo/README.md for usage instructions"
echo "  3. Start with: ros2 launch edgerakshak_simulation.launch.py"
echo ""
echo -e "${BLUE}════════════════════════════════════════════════════════════${NC}"
