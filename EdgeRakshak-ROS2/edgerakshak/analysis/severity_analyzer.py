#!/usr/bin/env python3
"""
EdgeRakshak AI - Enhanced Severity Analyzer

Upgraded from original analysis.py with:
- Multi-class support (cow, dog, pothole, person)
- Risk scoring system
- Priority-based alerts
- Statistical analysis
- Data logging

Original: analysis.py by Arunabh
Enhanced for: EdgeRakshak AI - Rural Tamil Nadu ADAS
"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import Int32, String
import json
import os
from datetime import datetime
from collections import defaultdict


class SeverityAnalyzer(Node):
    """
    Enhanced severity analyzer for multi-class detection with risk scoring
    """
    
    def __init__(self):
        super().__init__('severity_analyzer')
        
        # Declare parameters
        self.declare_parameter('log_directory', os.path.expanduser('~/.edgerakshak/logs'))
        self.declare_parameter('enable_logging', True)
        self.declare_parameter('pothole_large_threshold', 5000)  # px²
        self.declare_parameter('pothole_medium_threshold', 2000)
        self.declare_parameter('animal_proximity_threshold', 8000)  # bbox area threshold
        
        # Get parameters
        self.log_dir = self.get_parameter('log_directory').value
        self.enable_logging = self.get_parameter('enable_logging').value
        self.pothole_large_threshold = self.get_parameter('pothole_large_threshold').value
        self.pothole_medium_threshold = self.get_parameter('pothole_medium_threshold').value
        self.animal_proximity_threshold = self.get_parameter('animal_proximity_threshold').value
        
        # Create log directory
        if self.enable_logging:
            os.makedirs(self.log_dir, exist_ok=True)
            os.makedirs(os.path.join(self.log_dir, 'incidents'), exist_ok=True)
            os.makedirs(os.path.join(self.log_dir, 'statistics'), exist_ok=True)
        
        # Statistics tracking
        self.detection_stats = {
            'cow': {'count': 0, 'high_risk': 0, 'total_size': 0},
            'dog': {'count': 0, 'high_risk': 0, 'total_size': 0},
            'pothole': {'count': 0, 'large': 0, 'medium': 0, 'small': 0, 'total_size': 0},
            'person': {'count': 0, 'critical': 0, 'total_size': 0}
        }
        
        self.risk_scores = []  # Historical risk scores
        self.incident_log = []  # Critical incidents
        
        # Session info
        self.session_start = datetime.now()
        self.session_id = self.session_start.strftime("%Y%m%d_%H%M%S")
        
        # Subscriptions
        
        # Detection count (from detector)
        self.count_subscription = self.create_subscription(
            Int32,
            'counts_over_time',
            self.count_callback,
            10
        )
        
        # Size data (from detector) - primarily for potholes
        self.size_subscription = self.create_subscription(
            Int32,
            'size_real_time',
            self.size_callback,
            10
        )
        
        # YOLO alerts (from detector)
        self.alert_subscription = self.create_subscription(
            String,
            '/adas/alert',
            self.alert_callback,
            10
        )
        
        # Publishers
        
        # Risk score publisher
        self.risk_publisher = self.create_publisher(
            Int32,
            '/adas/risk_score',
            10
        )
        
        # Severity alert publisher
        self.severity_publisher = self.create_publisher(
            String,
            '/adas/severity_alert',
            10
        )
        
        # Statistics publisher (periodic)
        self.stats_publisher = self.create_publisher(
            String,
            '/adas/statistics',
            10
        )
        
        # Timer for periodic statistics
        self.stats_timer = self.create_timer(10.0, self.publish_statistics)
        
        # Timer for session summary
        self.summary_timer = self.create_timer(60.0, self.log_session_summary)
        
        self.get_logger().info("="*60)
        self.get_logger().info("EdgeRakshak Severity Analyzer Started!")
        self.get_logger().info("="*60)
        self.get_logger().info(f"Session ID: {self.session_id}")
        self.get_logger().info(f"Log Directory: {self.log_dir}")
        self.get_logger().info(f"Logging: {'Enabled' if self.enable_logging else 'Disabled'}")
        self.get_logger().info("="*60)
    
    def count_callback(self, msg):
        """Handle total detection count updates"""
        total_count = msg.data
        # This is cumulative total - we track individual classes via alerts
        pass
    
    def size_callback(self, msg):
        """
        Handle size data (primarily for potholes)
        Maintained for backward compatibility with original analysis.py
        """
        size = msg.data
        
        # Classify pothole by size
        if size > self.pothole_large_threshold:
            severity = "CRITICAL"
            category = "Large Pothole"
            risk_score = 80
            self.detection_stats['pothole']['large'] += 1
            
            self.get_logger().error(f'🚨 {severity}: {category} - Size: {size} px²')
            
            # Log incident
            self._log_incident('pothole', severity, size, risk_score)
            
        elif size > self.pothole_medium_threshold:
            severity = "WARNING"
            category = "Medium Pothole"
            risk_score = 50
            self.detection_stats['pothole']['medium'] += 1
            
            self.get_logger().warn(f'⚠️  {severity}: {category} - Size: {size} px²')
            
        else:
            severity = "INFO"
            category = "Small Pothole"
            risk_score = 20
            self.detection_stats['pothole']['small'] += 1
            
            self.get_logger().info(f'ℹ️  {severity}: {category} - Size: {size} px²')
        
        # Update statistics
        self.detection_stats['pothole']['total_size'] += size
        
        # Publish risk score
        self._publish_risk_score(risk_score)
        
        # Publish severity alert
        severity_msg = String()
        severity_msg.data = json.dumps({
            'class': 'pothole',
            'severity': severity,
            'category': category,
            'size': size,
            'risk_score': risk_score,
            'timestamp': datetime.now().isoformat()
        })
        self.severity_publisher.publish(severity_msg)
    
    def alert_callback(self, msg):
        """
        Handle YOLO detection alerts with multi-class support
        NEW: Integrated with edge_rakshak_detector.py
        """
        alert_text = msg.data
        
        # Parse alert to extract class and size
        # Expected format: "ALERT: COW detected! Distance: ~12450px²"
        try:
            class_name, size = self._parse_alert(alert_text)
            
            if class_name:
                self._analyze_detection(class_name, size)
        
        except Exception as e:
            self.get_logger().error(f"Error analyzing alert: {str(e)}")
    
    def _parse_alert(self, alert_text):
        """
        Parse alert message to extract class and size
        Returns: (class_name, size)
        """
        import re
        
        class_name = None
        size = 0.0
        
        # Extract class
        alert_upper = alert_text.upper()
        if "COW" in alert_upper:
            class_name = "cow"
        elif "DOG" in alert_upper:
            class_name = "dog"
        elif "POTHOLE" in alert_upper:
            class_name = "pothole"
        elif "PERSON" in alert_upper:
            class_name = "person"
        
        # Extract size (bbox area)
        match = re.search(r'(\d+)(?:px²|px)', alert_text)
        if match:
            size = float(match.group(1))
        
        return class_name, size
    
    def _analyze_detection(self, class_name, size):
        """
        Analyze detection and determine severity/risk
        """
        if class_name not in self.detection_stats:
            return
        
        # Update count
        self.detection_stats[class_name]['count'] += 1
        self.detection_stats[class_name]['total_size'] += size
        
        # Determine severity and risk based on class and size
        if class_name == 'person':
            severity, risk_score = self._analyze_person(size)
            
        elif class_name == 'cow':
            severity, risk_score = self._analyze_cow(size)
            
        elif class_name == 'dog':
            severity, risk_score = self._analyze_dog(size)
            
        elif class_name == 'pothole':
            severity, risk_score = self._analyze_pothole_by_size(size)
        
        else:
            severity = "UNKNOWN"
            risk_score = 0
        
        # Publish risk score
        self._publish_risk_score(risk_score)
        
        # Publish detailed severity alert
        severity_msg = String()
        severity_msg.data = json.dumps({
            'class': class_name,
            'severity': severity,
            'size': size,
            'risk_score': risk_score,
            'timestamp': datetime.now().isoformat()
        })
        self.severity_publisher.publish(severity_msg)
    
    def _analyze_person(self, size):
        """
        Analyze person detection
        HIGHEST PRIORITY - Always critical
        """
        self.detection_stats['person']['critical'] += 1
        
        if size > self.animal_proximity_threshold:
            severity = "CRITICAL"
            risk_score = 100  # Maximum risk
            self.get_logger().error(f'🚨🚨🚨 {severity}: PERSON VERY CLOSE! Size: {size} px² - EMERGENCY STOP!')
        else:
            severity = "CRITICAL"
            risk_score = 95
            self.get_logger().error(f'🚨 {severity}: PERSON detected! Size: {size} px² - STOP IMMEDIATELY!')
        
        # Always log person detection as incident
        self._log_incident('person', severity, size, risk_score)
        
        return severity, risk_score
    
    def _analyze_cow(self, size):
        """
        Analyze cow detection
        HIGH PRIORITY - Sacred animal, common on rural roads
        """
        if size > self.animal_proximity_threshold:
            # Very close - high risk
            severity = "CRITICAL"
            risk_score = 90
            self.detection_stats['cow']['high_risk'] += 1
            
            self.get_logger().error(f'🚨 {severity}: COW VERY CLOSE! Size: {size} px² - SLOW DOWN IMMEDIATELY!')
            self._log_incident('cow', severity, size, risk_score)
            
        elif size > self.animal_proximity_threshold * 0.5:
            # Moderately close - warning
            severity = "WARNING"
            risk_score = 70
            
            self.get_logger().warn(f'⚠️  {severity}: COW nearby - Size: {size} px² - Reduce speed!')
            
        else:
            # Far - informational
            severity = "INFO"
            risk_score = 40
            
            self.get_logger().info(f'ℹ️  {severity}: COW detected ahead - Size: {size} px²')
        
        return severity, risk_score
    
    def _analyze_dog(self, size):
        """
        Analyze dog detection
        MEDIUM PRIORITY - Common stray dogs on rural roads
        """
        if size > self.animal_proximity_threshold:
            # Very close - high risk
            severity = "WARNING"
            risk_score = 75
            self.detection_stats['dog']['high_risk'] += 1
            
            self.get_logger().warn(f'⚠️  {severity}: DOG VERY CLOSE! Size: {size} px² - Be careful!')
            self._log_incident('dog', severity, size, risk_score)
            
        elif size > self.animal_proximity_threshold * 0.5:
            # Moderately close
            severity = "WARNING"
            risk_score = 50
            
            self.get_logger().warn(f'⚠️  {severity}: DOG on road - Size: {size} px²')
            
        else:
            # Far
            severity = "INFO"
            risk_score = 25
            
            self.get_logger().info(f'ℹ️  {severity}: DOG detected - Size: {size} px²')
        
        return severity, risk_score
    
    def _analyze_pothole_by_size(self, size):
        """
        Analyze pothole by size
        Based on original analysis.py logic, updated thresholds
        """
        if size > self.pothole_large_threshold:
            severity = "CRITICAL"
            risk_score = 80
            self.detection_stats['pothole']['large'] += 1
            
            self.get_logger().error(f'🚨 {severity}: LARGE POTHOLE - Bad condition! Size: {size} px²')
            self._log_incident('pothole', severity, size, risk_score)
            
        elif size > self.pothole_medium_threshold:
            severity = "WARNING"
            risk_score = 50
            self.detection_stats['pothole']['medium'] += 1
            
            self.get_logger().warn(f'⚠️  {severity}: MEDIUM POTHOLE - Size: {size} px²')
            
        else:
            severity = "INFO"
            risk_score = 20
            self.detection_stats['pothole']['small'] += 1
            
            self.get_logger().info(f'ℹ️  {severity}: SMALL POTHOLE - Minor condition - Size: {size} px²')
        
        return severity, risk_score
    
    def _publish_risk_score(self, risk_score):
        """
        Publish risk score to /adas/risk_score topic
        Scale: 0-100 (0 = no risk, 100 = maximum risk)
        """
        self.risk_scores.append(risk_score)
        
        risk_msg = Int32()
        risk_msg.data = risk_score
        self.risk_publisher.publish(risk_msg)
    
    def _log_incident(self, class_name, severity, size, risk_score):
        """
        Log critical incidents to file
        """
        incident = {
            'timestamp': datetime.now().isoformat(),
            'class': class_name,
            'severity': severity,
            'size': size,
            'risk_score': risk_score,
            'session_id': self.session_id
        }
        
        self.incident_log.append(incident)
        
        if self.enable_logging:
            incident_file = os.path.join(
                self.log_dir, 
                'incidents', 
                f'incident_{self.session_id}.jsonl'
            )
            
            try:
                with open(incident_file, 'a') as f:
                    f.write(json.dumps(incident) + '\n')
            except Exception as e:
                self.get_logger().error(f"Failed to log incident: {str(e)}")
    
    def publish_statistics(self):
        """
        Publish periodic statistics summary
        """
        # Calculate statistics
        stats = {
            'session_id': self.session_id,
            'uptime_seconds': (datetime.now() - self.session_start).total_seconds(),
            'detections': self.detection_stats,
            'total_detections': sum(
                self.detection_stats[cls]['count'] 
                for cls in self.detection_stats
            ),
            'total_incidents': len(self.incident_log),
            'average_risk_score': (
                sum(self.risk_scores) / len(self.risk_scores)
                if self.risk_scores else 0
            ),
            'timestamp': datetime.now().isoformat()
        }
        
        # Publish to topic
        stats_msg = String()
        stats_msg.data = json.dumps(stats)
        self.stats_publisher.publish(stats_msg)
        
        # Log summary
        self.get_logger().info("="*60)
        self.get_logger().info(f"Statistics Summary (Session: {self.session_id})")
        self.get_logger().info("-"*60)
        self.get_logger().info(f"Total Detections: {stats['total_detections']}")
        self.get_logger().info(f"  Person: {self.detection_stats['person']['count']} "
                              f"(Critical: {self.detection_stats['person']['critical']})")
        self.get_logger().info(f"  Cow: {self.detection_stats['cow']['count']} "
                              f"(High Risk: {self.detection_stats['cow']['high_risk']})")
        self.get_logger().info(f"  Dog: {self.detection_stats['dog']['count']} "
                              f"(High Risk: {self.detection_stats['dog']['high_risk']})")
        self.get_logger().info(f"  Pothole: {self.detection_stats['pothole']['count']} "
                              f"(Large: {self.detection_stats['pothole']['large']}, "
                              f"Medium: {self.detection_stats['pothole']['medium']}, "
                              f"Small: {self.detection_stats['pothole']['small']})")
        self.get_logger().info(f"Total Incidents: {len(self.incident_log)}")
        self.get_logger().info(f"Avg Risk Score: {stats['average_risk_score']:.1f}/100")
        self.get_logger().info("="*60)
    
    def log_session_summary(self):
        """
        Log detailed session summary to file
        """
        if not self.enable_logging:
            return
        
        summary = {
            'session_id': self.session_id,
            'start_time': self.session_start.isoformat(),
            'current_time': datetime.now().isoformat(),
            'duration_seconds': (datetime.now() - self.session_start).total_seconds(),
            'statistics': self.detection_stats,
            'total_detections': sum(
                self.detection_stats[cls]['count'] 
                for cls in self.detection_stats
            ),
            'incidents': self.incident_log,
            'risk_scores': {
                'all': self.risk_scores,
                'average': sum(self.risk_scores) / len(self.risk_scores) if self.risk_scores else 0,
                'max': max(self.risk_scores) if self.risk_scores else 0,
                'min': min(self.risk_scores) if self.risk_scores else 0
            }
        }
        
        summary_file = os.path.join(
            self.log_dir,
            'statistics',
            f'session_{self.session_id}.json'
        )
        
        try:
            with open(summary_file, 'w') as f:
                json.dump(summary, f, indent=2)
        except Exception as e:
            self.get_logger().error(f"Failed to log session summary: {str(e)}")
    
    def shutdown(self):
        """
        Cleanup and final logging on shutdown
        """
        self.get_logger().info("="*60)
        self.get_logger().info("Severity Analyzer Shutting Down")
        self.get_logger().info("="*60)
        
        # Log final summary
        self.log_session_summary()
        
        # Print final statistics
        self.publish_statistics()
        
        self.get_logger().info(f"Session data saved to: {self.log_dir}")
        self.get_logger().info("="*60)


def main(args=None):
    """Main entry point"""
    rclpy.init(args=args)
    
    try:
        analyzer = SeverityAnalyzer()
        
        print("\n" + "="*60)
        print("EdgeRakshak Severity Analyzer - RUNNING")
        print("="*60)
        print("Analyzing:")
        print("  ✓ Person detections (CRITICAL priority)")
        print("  ✓ Cow detections (HIGH priority)")
        print("  ✓ Dog detections (MEDIUM priority)")
        print("  ✓ Pothole detections (Size-based severity)")
        print("\nRisk Scoring: 0-100 scale")
        print("  100 = Maximum risk (person very close)")
        print("  80+ = Critical (large pothole, cow very close)")
        print("  50-79 = Warning (medium pothole, dog close)")
        print("  <50 = Info (minor detections)")
        print("\nPress Ctrl+C to stop")
        print("="*60 + "\n")
        
        rclpy.spin(analyzer)
        
    except KeyboardInterrupt:
        print("\n\nShutting down Severity Analyzer...")
    except Exception as e:
        print(f"\nError: {str(e)}")
    finally:
        if 'analyzer' in locals():
            analyzer.shutdown()
            analyzer.destroy_node()
        rclpy.shutdown()
        print("Severity Analyzer stopped.\n")


if __name__ == '__main__':
    main()
