from setuptools import find_packages, setup
from glob import glob
import os

package_name = 'wei_pw9_feleves'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name), glob('launch/*launch.[pxy][yma]*')),
        (os.path.join('share', package_name, 'rviz'), glob('rviz/*.rviz')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Weisz Martin',
    maintainer_email='weiszmartin04@gmail.com',
    description='ROS 2 based diesel vehicle diagnostic simulator that generates sensor telemetry, evaluates engine states, and visualizes status using color-coded 3D markers in RViz2.',
    license='GNU General Public License v3.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'vehicle_sensor_sim = wei_pw9_feleves.vehicle_sensor_sim:main',
            'diagnostic_evaluator = wei_pw9_feleves.diagnostic_evaluator:main',
            'rviz_marker_visualizer = wei_pw9_feleves.rviz_marker_visualizer:main',
        ],
    },
)
