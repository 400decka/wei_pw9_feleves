"""Launch file for the diesel vehicle diagnostic simulation and RViz2."""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    """Start sensor simulator, evaluator, visualizer, RViz2, and parameter GUI."""
    pkg_share = get_package_share_directory('wei_pw9_feleves')
    rviz_config = os.path.join(pkg_share, 'rviz', 'diesel_diag.rviz')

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

    viz_node = Node(
        package='wei_pw9_feleves',
        executable='rviz_marker_visualizer',
        name='rviz_marker_visualizer',
        output='screen',
    )

    tf_node = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='map_tf_publisher',
        arguments=['0', '0', '0', '0', '0', '0', 'world', 'map'],
    )

    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_config],
        output='screen',
    )

    reconfig_node = Node(
        package='rqt_reconfigure',
        executable='rqt_reconfigure',
        name='rqt_reconfigure',
        output='screen',
    )

    return LaunchDescription([
        sensor_node,
        diag_node,
        viz_node,
        tf_node,
        rviz_node,
        reconfig_node,
    ])