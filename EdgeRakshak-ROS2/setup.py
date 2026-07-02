from setuptools import setup, find_packages
import os
from glob import glob

package_name = 'edgerakshak'

setup(
    name=package_name,
    version='1.0.0',
    packages=find_packages(),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # Include launch files
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        # Include config files (if any exist)
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml') if os.path.exists('config') else []),
    ],
    install_requires=[
        'setuptools',
        'ultralytics>=8.0.0',  # YOLO detector
        'opencv-python>=4.5.0',  # Computer vision
        'numpy>=1.19.0',  # Numerical operations
        'gTTS>=2.3.0',  # Text-to-speech for audio alerts
        'pygame>=2.1.0',  # Audio playback
    ],
    zip_safe=True,
    maintainer='Arunabh',
    maintainer_email='arunabh@edgerakshak.ai',
    description='EdgeRakshak AI - Affordable Offline ADAS for Rural Indian Roads',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'edge_rakshak_detector = edgerakshak.detection.edge_rakshak_detector:main',
            'vehicle_controller = edgerakshak.navigation.vehicle_controller:main',
            'severity_analyzer = edgerakshak.analysis.severity_analyzer:main',
        ],
    },
)
