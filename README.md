# ROS 2 Bag Anomaly Digest Node

> Field teams discover silent rosbag failures only after a test when gaps, topic floods, and clock jumps have already spoiled the data. This package analyzes JSONL event streams or rosbag2 metadata offline, ranks anomalies by severity, and runs as an rclpy node that publishes concise live digests.

**Stack:** Robotics - ROS 2

**Status:** v0.5.0 development checkpoint (2021-02-09)

## Recent checkpoints
- v0.1.0 (2020-01-05): Scaffold ROS 2 package metadata for bag anomaly digest
- v0.2.0 (2020-01-08): document Add analyzer configuration and clock-regression detection implementation notes in DEVLOG
- v0.3.0 (2021-01-27): Add analyzer configuration and clock-regression detection
- v0.4.0 (2021-02-01): review Detect per-topic silence gaps and burst rates in analyzer implementation notes in DEVLOG
- v0.5.0 (2021-02-09): capture Detect per-topic silence gaps and burst rates in analyzer implementation notes in DEVLOG

## Next milestone
- v0.6.0: Detect per-topic silence gaps and burst rates in analyzer
