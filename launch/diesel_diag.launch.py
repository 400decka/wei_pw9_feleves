"""Launch file for the diesel vehicle diagnostic simulation."""

from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    """Start sensor simulator and diagnostic evaluator nodes."""
    sensor_node = Node(
        package='wei_pw9_feleves',
        executable='vehicle_sensor_sim',
        name='vehicle_sensor_sim',
        output='screen',
    )

    diag_node = Node(
        package='wei_pw9_feleves',
        executable='diagnostic_evaluator',
        name='diagnostic_evaluator',
        output='screen',
    )

    return LaunchDescription([
        sensor_node,
        diag_node,
    ])