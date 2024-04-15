from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package="bag_anomaly_digest",
            executable="bag_anomaly_digest_node",
            name="bag_anomaly_digest",
            output="screen",
            parameters=[{
                "window_events": 500,
                "min_events": 10,
                "publish_period_s": 1.0,
                "silence_gap_s": 2.0,
                "critical_gap_s": 10.0,
                "burst_events": 20,
                "burst_window_s": 1.0,
            }],
        )
    ])
