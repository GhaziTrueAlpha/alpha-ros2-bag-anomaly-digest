# ROS 2 Bag Anomaly Digest Node

> Field teams discover silent rosbag failures only after a test when gaps, topic floods, and clock jumps have already spoiled the data. This package analyzes JSONL event streams or rosbag2 metadata offline, ranks anomalies by severity, and runs as an rclpy node that publishes concise live digests.

**Stack:** Robotics - ROS 2

**Status:** v0.14.0 development checkpoint (2025-12-02)

## Recent checkpoints
- v0.9.0 (2023-04-14): tighten Add rclpy live node publishing periodic JSON anomaly digests implementation notes in DEVLOG
- v0.10.0 (2023-08-01): Add rclpy live node publishing periodic JSON anomaly digests
- v0.11.0 (2024-04-15): Add launch file exposing live digest thresholds
- v0.12.0 (2024-04-19): polish Add sample telemetry fixture and clean-stream analyzer tests implementation notes in DEVLOG
- v0.13.0 (2025-11-20): Add sample telemetry fixture and clean-stream analyzer tests
- v0.14.0 (2025-12-02): tighten Add tests for gap burst clock regression and invalid rows implementation notes in DEVLOG

## Next milestone
- v0.15.0: Add tests for gap burst clock regression and invalid rows
