#!/usr/bin/env python3
"""
EdgeRakshak AI - Enhanced Vehicle Controller

Upgraded from original mover.py with:
- Integration with YOLO detector
- Bilingual audio alerts (English + Tamil)
- Adaptive speed control based on detections
- Priority-based alert system
- Compatible with new car model

Original: mover.py by Arunabh
Enhanced for: EdgeRakshak AI - Rural Tamil Nadu ADAS
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan, CameraInfo
from geometry_msgs.msg import Twist
from std_msgs.msg import Int32, String
from nav_msgs.msg import Odometry
from rclpy import qos
import image_geometry
import threading
import os
import time

# Audio libraries
try:
    from gtts import gTTS
    import pygame
    AUDIO_AVAILABLE = True
except ImportError:
    AUDIO_AVAILABLE = False
    print("WARNING: Audio libraries not installed. Install with: pip install gtts pygame")


class VehicleController(Node):
    """
    Enhanced vehicle controller with YOLO integration and bilingual alerts
    """
    
    camera_model = None
    
    def __init__(self):
        super().__init__('vehicle_controller')
        
        # Declare parameters
        self.declare_parameter('use_audio', True)
        self.declare_parameter('language', 'bilingual')  # 'english', 'tamil', 'bilingual'
        self.declare_parameter('alert_cooldown', 3.0)  # seconds between alerts
        self.declare_parameter('critical_distance', 5.0)  # meters (approximated from bbox size)
        self.declare_parameter('warning_distance', 15.0)
        self.declare_parameter('max_speed', 0.5)
        self.declare_parameter('min_speed', 0.1)
        
        # Get parameters
        self.use_audio = self.get_parameter('use_audio').value
        self.language = self.get_parameter('language').value
        self.alert_cooldown = self.get_parameter('alert_cooldown').value
        self.critical_distance_proxy = 8000  # bbox area threshold (px²)
        self.warning_distance_proxy = 3000
        self.max_speed = self.get_parameter('max_speed').value
        self.min_speed = self.get_parameter('min_speed').value
        
        # Initialize audio
        if self.use_audio and AUDIO_AVAILABLE:
            pygame.mixer.init()
            self.audio_cache = {}
            self.audio_cache_dir = os.path.expanduser('~/.edgerakshak/audio_cache')
            os.makedirs(self.audio_cache_dir, exist_ok=True)
            self.get_logger().info("Audio system initialized")
        else:
            self.use_audio = False
            if not AUDIO_AVAILABLE:
                self.get_logger().warn("Audio disabled - gtts or pygame not installed")
        
        # Alert tracking
        self.last_alert_time = {}  # {class_name: timestamp}
        self.current_detections = {}  # {class_name: {'count': int, 'closest_size': float}}
        
        # Subscriptions
        # Laser scan for obstacle avoidance
        self.scan_subscription = self.create_subscription(
            LaserScan, 
            'scan', 
            self.scan_callback, 
            10
        )
        
        # Camera info
        self.camera_info_sub = self.create_subscription(
            CameraInfo, 
            '/camera/camera_info',
            self.camera_info_callback, 
            qos_profile=qos.qos_profile_sensor_data
        )
        
        # Odometry for position tracking
        self.position_subscription = self.create_subscription(
            Odometry, 
            '/edgerakshak/odom',  # Updated for new car model
            self.odometry_callback, 
            10
        )
        
        # Detection counts (from original)
        self.count_subscription = self.create_subscription(
            Int32, 
            'counts_over_time', 
            self.count_callback, 
            10
        )
        
        # YOLO alerts (NEW!)
        self.alert_subscription = self.create_subscription(
            String,
            '/adas/alert',
            self.alert_callback,
            10
        )
        
        # Publisher for velocity commands
        self.publisher = self.create_publisher(
            Twist, 
            '/edgerakshak/cmd_vel',  # Updated for new car model
            10
        )
        
        # Position tracking
        self.initial_position = None
        self.current_position = None
        self.positions = []
        self.is_initial_position_reached = False
        
        # Vehicle state
        self.twist = Twist()
        self.current_speed = self.max_speed
        self.obstacle_detected = False
        
        # Detection statistics
        self.total_detections = 0
        
        # Timer for initial movement
        self.initial_movement_timer = self.create_timer(10.0, self.stop_initial_movement)
        
        # Alert messages dictionary
        self.alert_messages = self._init_alert_messages()
        
        self.get_logger().info("="*60)
        self.get_logger().info("EdgeRakshak Vehicle Controller Started!")
        self.get_logger().info("="*60)
        self.get_logger().info(f"Audio: {'Enabled' if self.use_audio else 'Disabled'}")
        self.get_logger().info(f"Language: {self.language}")
        self.get_logger().info(f"Speed range: {self.min_speed} - {self.max_speed} m/s")
        self.get_logger().info("="*60)
    
    def _init_alert_messages(self):
        """Initialize bilingual alert messages"""
        return {
            'cow': {
                'english': "Cow ahead! Slow down!",
                'tamil': "மாடு முன்னால்! வேகத்தைக் குறைக்கவும்!"
            },
            'dog': {
                'english': "Dog on road! Be careful!",
                'tamil': "நாய் சாலையில்! எச்சரிக்கையாக இருங்கள்!"
            },
            'pothole': {
                'english': "Pothole detected! Slow down!",
                'tamil': "சாலை குழி கண்டறியப்பட்டது! வேகத்தைக் குறைக்கவும்!"
            },
            'person': {
                'english': "Pedestrian ahead! Stop immediately!",
                'tamil': "நடந்து செல்பவர் முன்னால்! உடனே நிறுத்துங்கள்!"
            }
        }
    
    def scan_callback(self, msg):
        """
        Handle laser scan data for obstacle avoidance
        Original logic from mover.py, adapted for new car model
        """
        # Get minimum distance in front sector
        front_sector = msg.ranges[int(len(msg.ranges)/2) - 10 : int(len(msg.ranges)/2) + 10]
        min_distance = min(front_sector) if front_sector else float('inf')
        
        if min_distance < 0.55:  # Critical obstacle distance
            self.obstacle_detected = True
            self.twist.linear.x = 0.0  # Stop
            self.twist.angular.z = -0.8  # Rotate to avoid
            self.get_logger().warn(f"Obstacle detected at {min_distance:.2f}m - Avoiding")
        else:
            self.obstacle_detected = False
            self.twist.linear.x = self.current_speed  # Use adaptive speed
            self.twist.angular.z = 0.4  # Slight turn for patrol
        
        self.publisher.publish(self.twist)
        
        # Store initial position on first scan
        if self.initial_position is None and self.current_position is not None:
            self.initial_position = self.current_position
    
    def odometry_callback(self, msg):
        """
        Handle odometry for position tracking
        Original logic from mover.py
        """
        self.current_position = msg.pose.pose
        
        if len(self.positions) == 0:
            self.positions.append(msg.pose.pose)
        else:
            # Track significant position changes
            if self.distance_between_poses(msg.pose.pose, self.positions[-1]) > 0.05:
                self.positions.append(msg.pose.pose)
            
            # Check if returned to start
            if self.initial_position is not None:
                dist_to_start = self.distance_between_poses(msg.pose.pose, self.initial_position)
                
                if dist_to_start < 0.1:  # Within 10cm of start
                    if not self.is_initial_position_reached:
                        self.get_logger().info("="*60)
                        self.get_logger().info("Vehicle returned to starting position!")
                        self.get_logger().info(f"Total detections: {self.total_detections}")
                        self.get_logger().info("="*60)
                        self.is_initial_position_reached = True
                        
                        # Stop vehicle
                        self.twist.linear.x = 0.0
                        self.twist.angular.z = 0.0
                        self.publisher.publish(self.twist)
                elif self.is_initial_position_reached:
                    self.is_initial_position_reached = False
    
    def distance_between_poses(self, pose1, pose2):
        """Calculate Euclidean distance between two poses"""
        if pose1 is None or pose2 is None:
            return float('inf')
        
        if hasattr(pose1, 'position') and hasattr(pose2, 'position'):
            return ((pose1.position.x - pose2.position.x)**2 +
                    (pose1.position.y - pose2.position.y)**2 +
                    (pose1.position.z - pose2.position.z)**2)**0.5
        else:
            return float('inf')
    
    def camera_info_callback(self, msg):
        """Store camera model for future distance estimation"""
        if not self.camera_model:
            self.camera_model = image_geometry.PinholeCameraModel()
            self.camera_model.fromCameraInfo(msg)
    
    def count_callback(self, msg):
        """Handle detection count updates from YOLO detector"""
        self.total_detections = msg.data
        
        if self.is_initial_position_reached:
            self.get_logger().info(f'Total Detections: {self.total_detections}')
    
    def alert_callback(self, msg):
        """
        Handle alerts from YOLO detector
        NEW: Integrated with edge_rakshak_detector.py
        """
        alert_text = msg.data
        self.get_logger().info(f"Alert received: {alert_text}")
        
        # Parse alert to extract class and size
        # Expected format: "ALERT: COW detected! Distance: ~12450px²"
        try:
            if "COW" in alert_text.upper():
                self._handle_detection_alert('cow', alert_text)
            elif "DOG" in alert_text.upper():
                self._handle_detection_alert('dog', alert_text)
            elif "POTHOLE" in alert_text.upper():
                self._handle_detection_alert('pothole', alert_text)
            elif "PERSON" in alert_text.upper():
                self._handle_detection_alert('person', alert_text)
        except Exception as e:
            self.get_logger().error(f"Error processing alert: {str(e)}")
    
    def _handle_detection_alert(self, class_name, alert_text):
        """
        Handle specific detection alert with speed control and audio
        """
        current_time = time.time()
        
        # Check cooldown
        if class_name in self.last_alert_time:
            time_since_last = current_time - self.last_alert_time[class_name]
            if time_since_last < self.alert_cooldown:
                return  # Skip to avoid alert spam
        
        # Update last alert time
        self.last_alert_time[class_name] = current_time
        
        # Extract size from alert if available
        size = self._extract_size_from_alert(alert_text)
        
        # Adjust speed based on detection and size
        self._adjust_speed(class_name, size)
        
        # Trigger audio alert
        if self.use_audio:
            self._play_audio_alert(class_name)
        
        # Log alert
        self.get_logger().warn(f"⚠️  {class_name.upper()} detected! Speed adjusted to {self.current_speed:.2f} m/s")
    
    def _extract_size_from_alert(self, alert_text):
        """Extract bbox size from alert message"""
        try:
            # Look for pattern like "12450px²" or "Distance: ~12450"
            import re
            match = re.search(r'(\d+)(?:px²|px)', alert_text)
            if match:
                return float(match.group(1))
        except:
            pass
        return 0.0
    
    def _adjust_speed(self, class_name, size):
        """
        Adjust vehicle speed based on detection type and proximity
        """
        if not self.obstacle_detected:  # Only adjust if no physical obstacle
            if class_name == 'person':
                # Critical: Person detected - emergency braking
                self.current_speed = 0.0
                self.get_logger().error("🚨 EMERGENCY: Person detected - STOPPING!")
            
            elif class_name == 'cow':
                # High priority: Cow - slow down significantly
                if size > self.critical_distance_proxy:
                    self.current_speed = self.min_speed * 0.5  # Very slow
                else:
                    self.current_speed = self.min_speed
            
            elif class_name == 'pothole':
                # High priority: Large pothole - slow down
                if size > 5000:  # Large pothole
                    self.current_speed = self.min_speed * 1.5
                else:
                    self.current_speed = self.max_speed * 0.7
            
            elif class_name == 'dog':
                # Medium priority: Dog - moderate slowdown
                self.current_speed = self.max_speed * 0.6
            
            # Ensure speed is within bounds
            self.current_speed = max(0.0, min(self.current_speed, self.max_speed))
    
    def _play_audio_alert(self, class_name):
        """
        Play bilingual audio alert in a separate thread
        """
        if not self.use_audio or class_name not in self.alert_messages:
            return
        
        # Run audio in separate thread to avoid blocking
        thread = threading.Thread(target=self._audio_worker, args=(class_name,))
        thread.daemon = True
        thread.start()
    
    def _audio_worker(self, class_name):
        """
        Worker thread for audio playback
        """
        try:
            messages = self.alert_messages[class_name]
            
            # Determine which language(s) to play
            if self.language == 'bilingual':
                languages = ['english', 'tamil']
            elif self.language == 'tamil':
                languages = ['tamil']
            else:
                languages = ['english']
            
            for lang in languages:
                text = messages[lang]
                audio_file = self._get_or_create_audio(text, lang)
                
                if audio_file and os.path.exists(audio_file):
                    pygame.mixer.music.load(audio_file)
                    pygame.mixer.music.play()
                    
                    # Wait for playback to finish
                    while pygame.mixer.music.get_busy():
                        time.sleep(0.1)
                    
                    # Short pause between languages
                    if len(languages) > 1:
                        time.sleep(0.3)
        
        except Exception as e:
            self.get_logger().error(f"Audio playback error: {str(e)}")
    
    def _get_or_create_audio(self, text, lang):
        """
        Get cached audio file or create new one using gTTS
        """
        # Create filename from text hash
        import hashlib
        text_hash = hashlib.md5(text.encode()).hexdigest()
        filename = f"{lang}_{text_hash}.mp3"
        filepath = os.path.join(self.audio_cache_dir, filename)
        
        # Check cache
        if os.path.exists(filepath):
            return filepath
        
        # Create new audio file
        try:
            lang_code = 'ta' if lang == 'tamil' else 'en'
            tts = gTTS(text=text, lang=lang_code, slow=False)
            tts.save(filepath)
            self.get_logger().info(f"Created audio file: {filename}")
            return filepath
        except Exception as e:
            self.get_logger().error(f"Failed to create audio: {str(e)}")
            return None
    
    def stop_initial_movement(self):
        """Stop the initial movement timer"""
        self.initial_movement_timer.cancel()
        self.get_logger().info("Initial movement period completed")


def main(args=None):
    """Main entry point"""
    rclpy.init(args=args)
    
    try:
        controller = VehicleController()
        
        print("\n" + "="*60)
        print("EdgeRakshak Vehicle Controller - RUNNING")
        print("="*60)
        print("Features:")
        print("  ✓ YOLO detection integration")
        print("  ✓ Bilingual audio alerts (English + Tamil)")
        print("  ✓ Adaptive speed control")
        print("  ✓ Obstacle avoidance")
        print("  ✓ Position tracking")
        print("\nPress Ctrl+C to stop")
        print("="*60 + "\n")
        
        rclpy.spin(controller)
        
    except KeyboardInterrupt:
        print("\n\nShutting down Vehicle Controller...")
    except Exception as e:
        print(f"\nError: {str(e)}")
    finally:
        if 'controller' in locals():
            controller.destroy_node()
        rclpy.shutdown()
        print("Vehicle Controller stopped.\n")


if __name__ == '__main__':
    main()
