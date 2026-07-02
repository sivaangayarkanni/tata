# 🚀 How to Run EdgeRakshak AI

## ⚠️ Important Note for Windows Users

**This project is designed for Linux (Ubuntu 22.04) with ROS2 Humble.**

Since you're on Windows, you have **3 options**:

---

## Option 1: Use WSL2 (Windows Subsystem for Linux) ⭐ RECOMMENDED

### Step 1: Install WSL2
```powershell
# In PowerShell (Run as Administrator)
wsl --install -d Ubuntu-22.04
```

### Step 2: Restart your computer

### Step 3: Open Ubuntu terminal and install ROS2
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install ROS2 Humble
sudo apt install software-properties-common
sudo add-apt-repository universe
sudo apt update && sudo apt install curl -y

curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o /usr/share/keyrings/ros-archive-keyring.gpg

echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu $(. /etc/os-release && echo $UBUNTU_CODENAME) main" | sudo tee /etc/apt/sources.list.d/ros2.list > /dev/null

sudo apt update
sudo apt install ros-humble-desktop-full -y

# Setup environment
echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc
source ~/.bashrc
```

### Step 4: Install Dependencies
```bash
# ROS2 packages
sudo apt install -y \
    ros-humble-gazebo-ros-pkgs \
    ros-humble-cv-bridge \
    ros-humble-image-geometry \
    python3-pip

# Python packages
pip3 install ultralytics opencv-python numpy gTTS pygame
```

### Step 5: Access Your Project
```bash
# Your Windows C: drive is accessible at /mnt/c/
cd "/mnt/c/Users/Sivaangayarkanni S/Pothole-Detection-Assignment-By-Arunabh/EdgeRakshak-ROS2"
```

### Step 6: Build and Run
```bash
# Build
colcon build --packages-select edgerakshak
source install/setup.bash

# Download YOLO model
wget https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt -O best.pt

# Run the system
ros2 launch edgerakshak edgerakshak_full_system.launch.py
```

---

## Option 2: Use VirtualBox or VMware

### Step 1: Download Ubuntu 22.04
- Get ISO from: https://ubuntu.com/download/desktop

### Step 2: Create Virtual Machine
- Install VirtualBox: https://www.virtualbox.org/
- Create new VM with Ubuntu 22.04
- Allocate at least:
  - 4 CPU cores
  - 8GB RAM
  - 50GB storage

### Step 3: Install ROS2 in VM
Follow the same steps as WSL2 above (Steps 3-6)

---

## Option 3: Use Docker (Advanced)

### Step 1: Install Docker Desktop for Windows
- Download from: https://www.docker.com/products/docker-desktop/

### Step 2: Create Dockerfile
```dockerfile
FROM osrf/ros:humble-desktop-full

# Install dependencies
RUN apt-get update && apt-get install -y \
    ros-humble-gazebo-ros-pkgs \
    ros-humble-cv-bridge \
    python3-pip \
    && rm -rf /var/lib/apt/lists/*

RUN pip3 install ultralytics opencv-python numpy gTTS pygame

WORKDIR /workspace
```

### Step 3: Build and Run
```bash
docker build -t edgerakshak .
docker run -it --rm -v "C:\Users\Sivaangayarkanni S\Pothole-Detection-Assignment-By-Arunabh:/workspace" edgerakshak
```

---

## 📖 View Documentation

You don't need to run the system to view the documentation!

### Open in Browser (Windows Explorer)
1. Navigate to: `C:\Users\Sivaangayarkanni S\Pothole-Detection-Assignment-By-Arunabh`
2. Right-click on any `.md` file
3. Open with Notepad, VS Code, or any text editor

### Key Files to Read:
- **README.md** - Project overview and quick start
- **USAGE_GUIDE.md** - Complete user manual
- **QUICK_REFERENCE.md** - Quick commands reference
- **EDGERAKSHAK_ARCHITECTURE.md** - System design
- **PROJECT_COMPLETE.md** - Project summary

### In VS Code (If you have it):
1. Open VS Code
2. File → Open Folder
3. Select: `C:\Users\Sivaangayarkanni S\Pothole-Detection-Assignment-By-Arunabh`
4. Browse all files in the explorer panel

---

## 🎯 Quick Test (Once Linux is Setup)

### Test 1: Check Installation
```bash
# Verify ROS2
ros2 --version

# Verify package
ros2 pkg list | grep edgerakshak

# Expected output: edgerakshak
```

### Test 2: Run Detector Only
```bash
cd EdgeRakshak-ROS2
source install/setup.bash
./test_detector.sh
```

### Test 3: Run Full System
```bash
cd EdgeRakshak-ROS2
source install/setup.bash
ros2 launch edgerakshak edgerakshak_full_system.launch.py
```

### Expected Output:
```
============================================================
EdgeRakshak AI - Complete System Launch
============================================================
Starting Gazebo simulation...
Spawning EdgeRakshak vehicle...
Starting YOLO Detector...
Starting Vehicle Controller with Audio Alerts...
Starting Severity Analyzer...
============================================================
EdgeRakshak AI System Ready!
============================================================
```

---

## 📊 Monitor System

Once running, open new terminals and run:

```bash
# Terminal 1: See detection alerts
ros2 topic echo /adas/alert

# Terminal 2: See risk scores
ros2 topic echo /adas/risk_score

# Terminal 3: See statistics
ros2 topic echo /adas/statistics

# Terminal 4: Check camera FPS
ros2 topic hz /camera/image_raw
```

---

## 🛑 Stop System

Press `Ctrl+C` in the terminal where you launched the system.

---

## ❓ Troubleshooting

### "ROS2 not found"
- Make sure you've sourced the setup: `source /opt/ros/humble/setup.bash`

### "Package 'edgerakshak' not found"
- Build the package: `colcon build --packages-select edgerakshak`
- Source it: `source install/setup.bash`

### "Model file not found: best.pt"
```bash
cd EdgeRakshak-ROS2
wget https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt -O best.pt
```

### "Gazebo won't start"
```bash
# Set model path
export GAZEBO_MODEL_PATH=$GAZEBO_MODEL_PATH:~/Pothole-Detection-Assignment-By-Arunabh/gazebo/models
```

---

## 📚 Recommended Learning Path

If you're new to ROS2:

1. **Read the documentation first** (no installation needed!)
   - Start with `README.md`
   - Then `USAGE_GUIDE.md`

2. **Setup Linux environment** (WSL2 recommended)

3. **Install ROS2 Humble**

4. **Try the tutorials**:
   - https://docs.ros.org/en/humble/Tutorials.html

5. **Run EdgeRakshak AI**

---

## 💡 For Beginners

If this is your first time with ROS2:

### Easiest Option: **Watch it work in simulation**
1. Setup WSL2 (easiest for Windows users)
2. Install ROS2 Humble
3. Follow Step 6 above
4. You'll see Gazebo open with the car driving and detecting objects!

### Learn More:
- **ROS2 Tutorial**: https://docs.ros.org/en/humble/Tutorials.html
- **YOLO Tutorial**: https://docs.ultralytics.com/
- **Gazebo Tutorial**: http://gazebosim.org/tutorials

---

## 📞 Need Help?

1. Check **USAGE_GUIDE.md** for detailed instructions
2. Check **QUICK_REFERENCE.md** for quick commands
3. Check **Troubleshooting** sections in documentation
4. Open a GitHub issue with your error message

---

## 🎉 Summary

**To actually run the project:**
→ You need Linux (Ubuntu 22.04) with ROS2 Humble

**Best option for Windows users:**
→ Install WSL2 (Windows Subsystem for Linux)

**To view the project:**
→ Open any `.md` file in a text editor or VS Code

---

**Good luck! 🚀**
