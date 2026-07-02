#!/usr/bin/env python3
"""
EdgeRakshak AI - Gazebo Simulation Launch File

This launch file:
1. Launches Gazebo with the Tamil Nadu rural night world
2. Spawns the simple car model with front camera
3. Sets up necessary environment variables

Author: Arunabh
Project: EdgeRakshak AI - Affordable Offline ADAS for Rural Indian Roads
"""

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PythonExpression
from launch_ros.actions import Node


def generate_launch_description():
    
    # Get the path to the gazebo directory
    pkg_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    world_file = os.path.join(pkg_dir, 'worlds', 'tamil_nadu_rural_night.world')
    model_path = os.path.join(pkg_dir, 'models')
    
    # Set Gazebo model path
    if 'GAZEBO_MODEL_PATH' in os.environ:
        os.environ['GAZEBO_MODEL_PATH'] += ':' + model_path
    else:
        os.environ['GAZEBO_MODEL_PATH'] = model_path
    
    # Launch configuration variables
    use_sim_time = LaunchConfiguration('use_sim_time', default='true')
    gui = LaunchConfiguration('gui', default='true')
    headless = LaunchConfiguration('headless', default='false')
    world = LaunchConfiguration('world', default=world_file)
    
    # Declare launch arguments
    declare_use_sim_time_cmd = DeclareLaunchArgument(
        'use_sim_time',
        default_value='true',
        description='Use simulation (Gazebo) clock if true'
    )
    
    declare_gui_cmd = DeclareLaunchArgument(
        'gui',
        default_value='true',
        description='Set to "false" to run Gazebo headless'
    )
    
    declare_world_cmd = DeclareLaunchArgument(
        'world',
        default_value=world_file,
        description='Full path to world file to load'
    )
    
    # Start Gazebo server
    start_gazebo_server_cmd = ExecuteProcess(
        cmd=['gzserver',
             '--verbose',
             '-s', 'libgazebo_ros_init.so',
             '-s', 'libgazebo_ros_factory.so',
             world],
        output='screen'
    )
    
    # Start Gazebo client (GUI)
    start_gazebo_client_cmd = ExecuteProcess(
        condition=IfCondition(gui),
        cmd=['gzclient'],
        output='screen'
    )
    
    # Spawn the simple car model
    spawn_car_cmd = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=[
            '-entity', 'simple_car',
            '-file', os.path.join(model_path, 'simple_car', 'model.sdf'),
            '-x', '0.0',
            '-y', '0.0',
            '-z', '0.2',
            '-Y', '0.0',  # Yaw angle (facing forward along road)
        ],
        output='screen'
    )
    
    # Robot state publisher (optional - for TF tree)
    # robot_state_publisher_cmd = Node(
    #     package='robot_state_publisher',
    #     executable='robot_state_publisher',
    #     name='robot_state_publisher',
    #     output='screen',
    #     parameters=[{'use_sim_time': use_sim_time}]
    # )
    
    # Create the launch description and populate
    ld = LaunchDescription()
    
    # Declare the launch options
    ld.add_action(declare_use_sim_time_cmd)
    ld.add_action(declare_gui_cmd)
    ld.add_action(declare_world_cmd)
    
    # Add Gazebo commands
    ld.add_action(start_gazebo_server_cmd)
    ld.add_action(start_gazebo_client_cmd)
    
    # Spawn the car (with delay to ensure Gazebo is ready)
    ld.add_action(spawn_car_cmd)
    
    return ld
