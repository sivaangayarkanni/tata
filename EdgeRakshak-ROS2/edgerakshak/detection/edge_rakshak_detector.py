#!/usr/bin/env python3
"""
EdgeRakshak AI - Unified YOLO-based Detection Node

Replaces OpenCV color-based detection with Ultralytics YOLO for multi-class detection.
Maintains the original tracking, counting, and size calculation logic from magenta_pothole.py
and real_object_detector.py.

Classes Detected: cow, dog, pothole, person
Original Authors: Arunabh
Enhanced for: EdgeRakshak AI - Affordable Offline ADAS for Rural Indian Roads
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image, CameraInfo
from std_msgs.msg import Int32, String
from cv_bridge import CvBridge
import cv2
import numpy as np
import time
from rclpy.qos import qos_profile_sensor_data
import image_geometry

# Ultralytics YOLO
try:
    from ultralytics import YOLO
    YOLO_AVAILABLE = True
except ImportError:
    YOLO_AVAILABLE = False
    print("WARNING: Ultralytics not installed. Install with: pip install ultralytics")


class EdgeRakshakDetector(Node):
    """
    Unified YOLO-based detection node for EdgeRakshak AI ADAS system.
    Detects: cow, dog, pothole, person
    """
    
    def __init__(self):
        super().__init__('edge_rakshak_detector')
        
        # Declare parameters
        self.declare_parameter('model_path', 'best.pt')
        self.declare_parameter('confidence_threshold', 0.5)
        self.declare_parameter('device', 'cpu')  # 'cpu', 'cuda', or '0' for GPU
        self.declare_parameter('input_size', 640)
        self.declare_parameter('use_onnx', False)
        self.declare_parameter('show_display', True)
        self.declare_parameter('min_distance_threshold', 50.0)  # pixels
        
        # Get parameters
        model_path = self.get_parameter('model_path').value
        self.conf_threshold = self.get_parameter('confidence_threshold').value
        device = self.get_parameter('device').value
        self.input_size = self.get_parameter('input_size').value
        use_onnx = self.get_parameter('use_onnx').value
        self.show_display = self.get_parameter('show_display').value
        self.min_distance_threshold = self.get_parameter('min_distance_threshold').value
        
        # Initialize YOLO model
        if not YOLO_AVAILABLE:
            self.get_logger().error("Ultralytics YOLO not available. Cannot initialize detector.")
            raise ImportError("ultralytics package not found")
        
        try:
            self.get_logger().info(f"Loading YOLO model from: {model_path}")
            self.model = YOLO(model_path)
            
            # Run a dummy inference to initialize the model
            dummy_img = np.zeros((640, 640, 3), dtype=np.uint8)
            _ = self.model(dummy_img, verbose=False)
            
            self.get_logger().info(f"YOLO model loaded successfully on device: {device}")
        except Exception as e:
            self.get_logger().error(f"Failed to load YOLO model: {str(e)}")
            raise
        
        # Class names (update based on your trained model)
        self.class_names = ['cow', 'dog', 'pothole', 'person']
        self.get_logger().info(f"Detection classes: {self.class_names}")
        
        # CV Bridge
        self.cv_bridge = CvBridge()
        
        # Camera model (for distance estimation)
        self.camera_model = None
        
        # Tracking data structures (from original code)
        self.tracked_objects = {}  # {track_id: {'class': str, 'bbox': tuple, 'size': float, 'tracked': bool}}
        self.next_track_id = 0
        self.cumulative_count = {'cow': 0, 'dog': 0, 'pothole': 0, 'person': 0}
        self.cumulative_count_total = 0
        
        # Size tracking (from magenta_pothole.py)
        self.size_real_time = []
        self.counts_over_time = []
        
        # Performance tracking
        self.inference_times = []
        self.frame_count = 0
        self.last_fps_time = time.time()
        self.current_fps = 0.0
        
        # Subscribers
        self.image_sub = self.create_subscription(
            Image,
            '/camera/image_raw',
            self.image_callback,
            qos_profile=qos_profile_sensor_data
        )
        
        self.camera_info_sub = self.create_subscription(
            CameraInfo,
            '/camera/camera_info',
            self.camera_info_callback,
            qos_profile=qos_profile_sensor_data
        )
        
        # Publishers (maintaining compatibility with original topics)
        self.counts_publisher = self.create_publisher(Int32, 'counts_over_time', 10)
        self.size_publisher = self.create_publisher(Int32, 'size_real_time', 10)
        self.alert_publisher = self.create_publisher(String, '/adas/alert', 10)
        
        # Timer for periodic publishing
        self.create_timer(1.0, self.publish_counts_callback)
        
        self.get_logger().info("EdgeRakshak Detector initialized successfully!")
        self.get_logger().info(f"Subscribing to: /camera/image_raw")
        self.get_logger().info(f"Publishing to: counts_over_time, size_real_time, /adas/alert")
    
    def camera_info_callback(self, msg):
        """Store camera calibration info for distance estimation"""
        if not self.camera_model:
            self.camera_model = image_geometry.PinholeCameraModel()
            self.camera_model.fromCameraInfo(msg)
            self.get_logger().info("Camera model initialized")
    
    def image_callback(self, msg):
        """Main image processing callback with YOLO detection"""
        try:
            # Convert ROS Image to OpenCV
            cv_image = self.cv_bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        except Exception as e:
            self.get_logger().error(f'Error converting image: {str(e)}')
            return
        
        # Run YOLO detection
        start_time = time.time()
        detections = self.detect_objects(cv_image)
        inference_time = (time.time() - start_time) * 1000  # Convert to ms
        self.inference_times.append(inference_time)
        
        # Track objects and update counts
        self.track_and_count(detections)
        
        # Draw annotations
        annotated_image = self.draw_annotations(cv_image, detections, inference_time)
        
        # Publish data
        self.publish_data(detections)
        
        # Display
        if self.show_display:
            cv2.imshow('EdgeRakshak AI - YOLO Detection', annotated_image)
            cv2.waitKey(1)
        
        # Update FPS
        self.frame_count += 1
        current_time = time.time()
        if current_time - self.last_fps_time >= 1.0:
            self.current_fps = self.frame_count / (current_time - self.last_fps_time)
            self.frame_count = 0
            self.last_fps_time = current_time
            
            # Log performance stats
            if len(self.inference_times) > 0:
                avg_inference = np.mean(self.inference_times[-30:])  # Last 30 frames
                self.get_logger().info(
                    f"FPS: {self.current_fps:.1f} | "
                    f"Inference: {avg_inference:.1f}ms | "
                    f"Total detections: {self.cumulative_count_total}"
                )
    
    def detect_objects(self, image):
        """
        Run YOLO inference on the image
        Returns: List of detections [{'class': str, 'bbox': (x1, y1, x2, y2), 'conf': float, 'size': float}]
        """
        # Run YOLO inference
        results = self.model(image, conf=self.conf_threshold, verbose=False, imgsz=self.input_size)
        
        detections = []
        
        # Parse results
        for result in results:
            boxes = result.boxes
            
            for box in boxes:
                # Extract bbox coordinates
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                conf = float(box.conf[0].cpu().numpy())
                cls_id = int(box.cls[0].cpu().numpy())
                
                # Get class name
                if cls_id < len(self.class_names):
                    class_name = self.class_names[cls_id]
                else:
                    # Use YOLO's class names if available
                    try:
                        class_name = result.names[cls_id]
                    except:
                        class_name = f"class_{cls_id}"
                
                # Calculate bounding box area (size proxy)
                width = x2 - x1
                height = y2 - y1
                bbox_area = width * height
                
                # Calculate center
                center_x = (x1 + x2) / 2
                center_y = (y1 + y2) / 2
                
                detection = {
                    'class': class_name,
                    'bbox': (int(x1), int(y1), int(x2), int(y2)),
                    'center': (int(center_x), int(center_y)),
                    'conf': conf,
                    'size': bbox_area,
                    'width': width,
                    'height': height
                }
                
                detections.append(detection)
        
        return detections
    
    def track_and_count(self, detections):
        """
        Track objects across frames to avoid duplicate counting
        Based on logic from magenta_pothole.py
        """
        # Mark all existing tracks as not seen in this frame
        for track_id in self.tracked_objects:
            self.tracked_objects[track_id]['tracked'] = False
        
        # List to store new detections that don't match existing tracks
        new_detections = []
        
        for detection in detections:
            det_center = detection['center']
            det_class = detection['class']
            det_bbox = detection['bbox']
            
            # Try to match with existing tracks
            matched = False
            for track_id, tracked_obj in self.tracked_objects.items():
                if tracked_obj['class'] != det_class:
                    continue
                
                # Calculate distance between centers
                tracked_center = tracked_obj['center']
                distance = self.calculate_euclidean_distance(det_center, tracked_center)
                
                # If close enough, consider it the same object
                if distance < self.min_distance_threshold:
                    # Update the track
                    self.tracked_objects[track_id]['bbox'] = det_bbox
                    self.tracked_objects[track_id]['center'] = det_center
                    self.tracked_objects[track_id]['size'] = detection['size']
                    self.tracked_objects[track_id]['tracked'] = True
                    matched = True
                    break
            
            # If no match found, it's a new detection
            if not matched:
                new_detections.append(detection)
        
        # Add new detections as new tracks
        for detection in new_detections:
            track_id = self.next_track_id
            self.next_track_id += 1
            
            self.tracked_objects[track_id] = {
                'class': detection['class'],
                'bbox': detection['bbox'],
                'center': detection['center'],
                'size': detection['size'],
                'tracked': True,
                'first_seen_frame': self.frame_count
            }
            
            # Increment cumulative count
            if detection['class'] in self.cumulative_count:
                self.cumulative_count[detection['class']] += 1
            self.cumulative_count_total += 1
            
            # Store size for potholes (from magenta_pothole.py)
            if detection['class'] == 'pothole':
                self.size_real_time.append(detection['size'])
            
            self.get_logger().info(
                f"New {detection['class']} detected! "
                f"ID: {track_id}, Size: {detection['size']:.0f}px²"
            )
        
        # Remove tracks that weren't seen in this frame (disappeared objects)
        tracks_to_remove = [
            track_id for track_id, obj in self.tracked_objects.items()
            if not obj['tracked']
        ]
        
        for track_id in tracks_to_remove:
            del self.tracked_objects[track_id]
        
        # Update counts over time
        self.counts_over_time.append(self.cumulative_count_total)
    
    def calculate_euclidean_distance(self, point1, point2):
        """Calculate Euclidean distance between two points"""
        return np.sqrt((point1[0] - point2[0]) ** 2 + (point1[1] - point2[1]) ** 2)
    
    def draw_annotations(self, image, detections, inference_time):
        """Draw bounding boxes, labels, and stats on the image"""
        annotated = image.copy()
        
        # Define colors for each class (BGR format)
        colors = {
            'cow': (0, 165, 255),      # Orange
            'dog': (255, 0, 255),       # Magenta
            'pothole': (0, 0, 255),     # Red
            'person': (0, 255, 0),      # Green
            'default': (255, 255, 255)  # White
        }
        
        # Draw detections
        for detection in detections:
            x1, y1, x2, y2 = detection['bbox']
            class_name = detection['class']
            conf = detection['conf']
            size = detection['size']
            
            # Get color
            color = colors.get(class_name, colors['default'])
            
            # Draw bounding box
            cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)
            
            # Prepare label
            label = f"{class_name}: {conf:.2f}"
            size_label = f"Size: {size:.0f}px²"
            
            # Draw label background
            (label_w, label_h), _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
            cv2.rectangle(annotated, (x1, y1 - label_h - 10), (x1 + label_w, y1), color, -1)
            
            # Draw label text
            cv2.putText(annotated, label, (x1, y1 - 5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            
            # Draw size below bbox
            cv2.putText(annotated, size_label, (x1, y2 + 20),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        
        # Draw stats overlay
        stats_y = 30
        stats_x = 10
        
        # Background for stats
        cv2.rectangle(annotated, (5, 5), (350, 180), (0, 0, 0), -1)
        cv2.rectangle(annotated, (5, 5), (350, 180), (255, 255, 255), 2)
        
        # Title
        cv2.putText(annotated, "EdgeRakshak AI - YOLO Detector",
                   (stats_x, stats_y), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        stats_y += 25
        
        # Inference time
        cv2.putText(annotated, f"Inference: {inference_time:.1f}ms",
                   (stats_x, stats_y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        stats_y += 20
        
        # FPS
        cv2.putText(annotated, f"FPS: {self.current_fps:.1f}",
                   (stats_x, stats_y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        stats_y += 20
        
        # Total detections
        cv2.putText(annotated, f"Total Detected: {self.cumulative_count_total}",
                   (stats_x, stats_y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        stats_y += 25
        
        # Per-class counts
        for class_name in ['cow', 'dog', 'pothole', 'person']:
            count = self.cumulative_count.get(class_name, 0)
            color = colors.get(class_name, colors['default'])
            cv2.putText(annotated, f"{class_name.capitalize()}: {count}",
                       (stats_x, stats_y), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
            stats_y += 20
        
        return annotated
    
    def publish_data(self, detections):
        """Publish detection data to ROS topics"""
        # Publish cumulative count (maintaining compatibility with original)
        if len(self.counts_over_time) > 0:
            counts_msg = Int32()
            counts_msg.data = self.counts_over_time[-1]
            self.counts_publisher.publish(counts_msg)
        
        # Publish latest pothole size (maintaining compatibility with original)
        if len(self.size_real_time) > 0:
            size_msg = Int32()
            size_msg.data = int(self.size_real_time[-1])
            self.size_publisher.publish(size_msg)
        
        # Publish alerts for high-priority detections
        for detection in detections:
            if detection['class'] in ['cow', 'person']:
                alert_msg = String()
                alert_msg.data = f"ALERT: {detection['class'].upper()} detected! Distance: ~{detection['size']:.0f}px²"
                self.alert_publisher.publish(alert_msg)
            elif detection['class'] == 'pothole' and detection['size'] > 5000:
                alert_msg = String()
                alert_msg.data = f"ALERT: Large POTHOLE detected! Size: {detection['size']:.0f}px²"
                self.alert_publisher.publish(alert_msg)
    
    def publish_counts_callback(self):
        """Periodic callback to publish counts (from real_object_detector.py)"""
        if len(self.counts_over_time) > 0:
            counts_msg = Int32()
            counts_msg.data = self.counts_over_time[-1]
            self.counts_publisher.publish(counts_msg)
    
    def get_counts_over_time(self):
        """Getter for counts (maintaining API compatibility)"""
        return self.counts_over_time
    
    def get_size_real_time(self):
        """Getter for sizes (maintaining API compatibility)"""
        return self.size_real_time


def main(args=None):
    """Main entry point"""
    rclpy.init(args=args)
    
    try:
        detector = EdgeRakshakDetector()
        
        print("\n" + "="*60)
        print("EdgeRakshak AI - YOLO Detector Started!")
        print("="*60)
        print("Detecting: cow, dog, pothole, person")
        print("Press Ctrl+C to stop")
        print("="*60 + "\n")
        
        rclpy.spin(detector)
        
    except KeyboardInterrupt:
        print("\n\nShutting down EdgeRakshak Detector...")
    except Exception as e:
        print(f"\nError: {str(e)}")
    finally:
        # Print final statistics
        if 'detector' in locals():
            print("\n" + "="*60)
            print("Final Statistics:")
            print("="*60)
            print(f"Total Detections: {detector.cumulative_count_total}")
            for class_name, count in detector.cumulative_count.items():
                print(f"  {class_name.capitalize()}: {count}")
            
            if len(detector.inference_times) > 0:
                avg_inference = np.mean(detector.inference_times)
                print(f"\nAverage Inference Time: {avg_inference:.1f}ms")
            
            print("="*60 + "\n")
            
            detector.destroy_node()
        
        rclpy.shutdown()
        cv2.destroyAllWindows()


if __name__ == '__main__':
    main()
