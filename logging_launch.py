from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(
            package='uav_data_logging_node',
            executable='logging_node',
            name='logging_node'
        )
    ])