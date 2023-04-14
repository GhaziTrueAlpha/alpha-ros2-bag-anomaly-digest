# ROS 2 Bag Anomaly Digest Node

> Field teams discover silent rosbag failures only after a test when gaps, topic floods, and clock jumps have already spoiled the data. This package analyzes JSONL event streams or rosbag2 metadata offline, ranks anomalies by severity, and runs as an rclpy node that publishes concise live digests.

**Stack:** Robotics - ROS 2

**Status:** v0.9.0 development checkpoint (2023-04-14)

## Recent checkpoints
- v0.4.0 (2021-02-01): review Detect per-topic silence gaps and burst rates in analyzer implementation notes in DEVLOG
- v0.5.0 (2021-02-09): capture Detect per-topic silence gaps and burst rates in analyzer implementation notes in DEVLOG
- v0.6.0 (2021-04-27): Detect per-topic silence gaps and burst rates in analyzer
- v0.7.0 (2022-12-21): Add JSONL and rosbag2 metadata readers with rate digest
- v0.8.0 (2023-04-06): Add offline digest CLI with JSON output and exit codes
- v0.9.0 (2023-04-14): tighten Add rclpy live node publishing periodic JSON anomaly digests implementation notes in DEVLOG

## Next milestone
- v0.10.0: Add rclpy live node publishing periodic JSON anomaly digests
