# ROS 2 Bag Anomaly Digest Node

> Field teams discover silent rosbag failures only after a test when gaps, topic floods, and clock jumps have already spoiled the data. This package analyzes JSONL event streams or rosbag2 metadata offline, ranks anomalies by severity, and runs as an rclpy node that publishes concise live digests.

**Stack:** Robotics - ROS 2

**Status:** v0.22.0 development checkpoint (2026-11-13)

## Recent checkpoints
- v0.17.0 (2026-09-23): summarize Harden analyzer config validation and strict metadata parsing implementation notes in DEVLOG
- v0.18.0 (2026-10-17): Harden analyzer config validation and strict metadata parsing
- v0.19.0 (2026-10-21): clarify Harden node parameter validation and CLI report error paths implementation notes in DEVLOG
- v0.20.0 (2026-11-05): tighten summarizer_node.py design notes ahead of v0.21.0
- v0.21.0 (2026-11-05): Harden node parameter validation and CLI report error paths
- v0.22.0 (2026-11-13): polish Add edge-case contract tests and bump package version implementation notes in DEVLOG

## Next milestone
- v1.0.0: Add edge-case contract tests and bump package version
