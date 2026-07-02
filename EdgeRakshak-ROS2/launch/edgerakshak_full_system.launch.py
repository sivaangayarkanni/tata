#!/usr/bin/env python3
"""
EdgeRakshak AI - Complete System Launch File

Launches the entire EdgeRakshak AI ADAS system:
1. Gazebo simulation with Tamil Nadu rural night world
2. Simple car model with front camera
3. YOLO detector node (multi-class detection)
4. Vehicle controller node (navigation + audio alerts)
5. Severity analyzer node (risk scoring + logging)

Author: Arunabh
Project: EdgeRakshak AI - Affordable Offline ADAS for Rural Indian Roads
Target: Tamil Nadu, India
"""

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    ExecuteProcess,
    IncludeLaunchDescription,
    TimerAction,
    LogInfo
)
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PythonExpression
from launch_ros.actions import Node


def generate_launch_description():
    """
    Generate the complete EdgeRakshak AI system launch description
    """
    
    # Get package directories
    try:
        pkg_dir = get_package_share_directory('edgerakshak')
    except:
        pkg_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    
    # Gazebo paths
    gazebo_dir = os.path.join(
        os.path.dirname(os.path.dirname(pkg_dir)),
        'gazebo'
    )
    world_file = os.path.join(gazebo_dir, 'worlds', 'tamil_nadu_rural_night.world')
    model_path = os.path.join(gazebo_dir, 'models')
    car_model = os.path.join(model_path, 'simple_car', 'model.sdf')
    
    # Set Gazebo model path
    if 'GAZEBO_MODEL_PATH' in os.environ:
        os.environ['GAZEBO_MODEL_PATH'] += ':' + model_path
    else:
        os.environ['GAZEBO_MODEL_PATH'] = model_path
    
    # Launch arguments
    declare_use_sim_time = DeclareLaunchArgument(
        'use_sim_time',
        default_value='true',
        description='Use simulation (Gazebo) clock'
    )
    
    declare_gui = DeclareLaunchArgument(
        'gui',
        default_value='true',
        description='Launch Gazebo GUI'
    )
    
    declare_yolo_model = DeclareLaunchArgument(
        'yolo_model',
        default_value='best.pt',
        description='YOLO model path (relative or absolute)'
    )
    
    declare_yolo_device = DeclareLaunchArgument(
        'yolo_device',
        default_value='cpu',
        description='YOLO inference device (cpu, cuda, 0)'
    )
    
    declare_yolo_confidence = DeclareLaunchArgument(
        'yolo_confidence',
        default_value='0.5',
        description='YOLO confidence threshold (0.0-1.0)'
    )
    
    declare_use_audio = DeclareLaunchArgument(
        'use_audio',
        default_value='true',
        description='Enable audio alerts in vehicle controller'
    )
    
    declare_language = DeclareLaunchArgument(
        'language',
        default_value='bilingual',
        description='Alert language: english, tamil, or bilingual'
    )
    
    declare_enable_logging = DeclareLaunchArgument(
        'enable_logging',
        default_value='true',
        description='Enable severity analyzer logging'
    )
    
    declare_show_display = DeclareLaunchArgument(
        'show_display',
        default_value='true',
        description='Show YOLO detector OpenCV window'
    )
    
    # Get launch configurations
    use_sim_time = LaunchConfiguration('use_sim_time')
    gui = LaunchConfiguration('gui')
    yolo_model = LaunchConfiguration('yolo_model')
    yolo_device = LaunchConfiguration('yolo_device')
    yolo_confidence = LaunchConfiguration('yolo_confidence')
    use_audio = LaunchConfiguration('use_audio')
    language = LaunchConfiguration('language')
    enable_logging = LaunchConfiguration('enable_logging')
    show_display = LaunchConfiguration('show_display')
    
    # =========================================================================
    # 1. GAZEBO SIMULATION
    # =========================================================================
    
    start_gazebo_server = ExecuteProcess(
        cmd=['gzserver',
             '--verbose',
             '-s', 'libgazebo_ros_init.so',
             '-s', 'libgazebo_ros_factory.so',
             world_file],
        output='screen',
        shell=False
    )
    
    start_gazebo_client = ExecuteProcess(
        condition=IfCondition(gui),
        cmd=['gzclient'],
        output='screen',
        shell=False
    )
    
    # =========================================================================
    # 2. SPAWN CAR MODEL
    # =========================================================================
    
    spawn_car = TimerAction(
        period=5.0,  # Wait 5 seconds for Gazebo to start
        actions=[
            LogInfo(msg="Spawning EdgeRakshak vehicle..."),
            Node(
                package='gazebo_ros',
                executable='spawn_entity.py',
                arguments=[
                    '-entity', 'edgerakshak_car',
                    '-file', car_model,
                    '-x', '0.0',
                    '-y', '0.0',
                    '-z', '0.2',
                    '-Y', '0.0',  # Yaw angle
                ],
                output='screen'
            )
        ]
    )
    
    # =========================================================================
    # 3. YOLO DETECTOR NODE
    # =========================================================================
    
    yolo_detector_node = TimerAction(
        period=10.0,  # Wait 10 seconds for camera to be ready
        actions=[
            LogInfo(msg="Starting YOLO Detector..."),
            Node(
                package='edgerakshak',
                executable='edge_rakshak_detector',
                name='edge_rakshak_detector',
                output='screen',
                parameters=[{
                    'use_sim_time': use_sim_time,
                    'model_path': yolo_model,
                    'device': yolo_device,
                    'confidence_threshold': yolo_confidence,
                    'show_display': show_display,
                    'input_size': 640,
                    'min_distance_threshold': 50.0
                }],
                remappings=[
                    ('/camera/image_raw', '/camera/image_raw'),
                    ('/camera/camera_info', '/camera/camera_info'),
                ]
            )
        ]
    )
    
    # =========================================================================
    # 4. VEHICLE CONTROLLER NODE (Navigation + Audio)
    # =========================================================================
    
    vehicle_controller_node = TimerAction(
        period=12.0,  # Wait for detector to initialize
        actions=[
            LogInfo(msg="Starting Vehicle Controller with Audio Alerts..."),
            Node(
                package='edgerakshak',
                executable='vehicle_controller',
                name='vehicle_controller',
                output='screen',
                parameters=[{
                    'use_sim_time': use_sim_time,
                    'use_audio': use_audio,
                    'language': language,
                    'alert_cooldown': 3.0,
                    'max_speed': 0.5,
                    'min_speed': 0.1
                }],
                remappings=[
                    ('/edgerakshak/cmd_vel', '/edgerakshak/cmd_vel'),
                    ('/edgerakshak/odom', '/edgerakshak/odom'),
                    ('/camera/camera_info', '/camera/camera_info'),
                ]
            )
        ]
    )
    
    # =========================================================================
    # 5. SEVERITY ANALYZER NODE
    # =========================================================================
    
    severity_analyzer_node = TimerAction(
        period=13.0,  # Start with other nodes
        actions=[
            LogInfo(msg="Starting Severity Analyzer..."),
            Node(
                package='edgerakshak',
                executable='severity_analyzer',
                name='severity_analyzer',
                output='screen',
                parameters=[{
                    'use_sim_time': use_sim_time,
                    'enable_logging': enable_logging,
                    'pothole_large_threshold': 5000,
                    'pothole_medium_threshold': 2000,
                    'animal_proximity_threshold': 8000
                }]
            )
        ]
    )
    
    # =========================================================================
    # LAUNCH DESCRIPTION
    # =========================================================================
    
    ld = LaunchDescription()
    
    # Add launch arguments
    ld.add_action(declare_use_sim_time)
    ld.add_action(declare_gui)
    ld.add_action(declare_yolo_model)
    ld.add_action(declare_yolo_device)
    ld.add_action(declare_yolo_confidence)
    ld.add_action(declare_use_audio)
    ld.add_action(declare_language)
    ld.add_action(declare_enable_logging)
    ld.add_action(declare_show_display)
    
    # Add startup message
    ld.add_action(LogInfo(msg="="*60))
    ld.add_action(LogInfo(msg="EdgeRakshak AI - Complete System Launch"))
    ld.add_action(LogInfo(msg="="*60))
    ld.add_action(LogInfo(msg="Starting Gazebo simulation..."))
    
    # Add Gazebo
    ld.add_action(start_gazebo_server)
    ld.add_action(start_gazebo_client)
    
    # Add vehicle spawn
    ld.add_action(spawn_car)
    
    # Add EdgeRakshak nodes (with delays)
    ld.add_action(yolo_detector_node)
    ld.add_action(vehicle_controller_node)
    ld.add_action(severity_analyzer_node)
    
    # Add completion message
    ld.add_action(TimerAction(
        period=15.0,
        actions=[
            LogInfo(msg="="*60),
            LogInfo(msg="EdgeRakshak AI System Ready!"),
            LogInfo(msg="="*60),
            LogInfo(msg="Components:"),
            LogInfo(msg="  ✓ Gazebo Simulation (Tamil Nadu Rural Night)"),
            LogInfo(msg="  ✓ Vehicle Model (Simple Car with Camera)"),
            LogInfo(msg="  ✓ YOLO Detector (Cow, Dog, Pothole, Person)"),
            LogInfo(msg="  ✓ Vehicle Controller (Navigation + Audio)"),
            LogInfo(msg="  ✓ Severity Analyzer (Risk Scoring + Logging)"),
            LogInfo(msg="="*60),
            LogInfo(msg="Monitoring:"),
            LogInfo(msg="  ros2 topic echo /adas/alert"),
            LogInfo(msg="  ros2 topic echo /adas/risk_score"),
            LogInfo(msg="  ros2 topic echo /adas/statistics"),
            LogInfo(msg="="*60),
            LogInfo(msg="Press Ctrl+C to stop all nodes"),
            LogInfo(msg="="*60)
        ]
    ))
    
    return ld
