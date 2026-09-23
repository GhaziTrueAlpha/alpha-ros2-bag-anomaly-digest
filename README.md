# ROS 2 Bag Anomaly Digest Node

> Field teams discover silent rosbag failures only after a test when gaps, topic floods, and clock jumps have already spoiled the data. This package analyzes JSONL event streams or rosbag2 metadata offline, ranks anomalies by severity, and runs as an rclpy node that publishes concise live digests.

**Stack:** Robotics - ROS 2

**Status:** v0.17.0 development checkpoint (2026-09-23)

## Recent checkpoints
- v0.12.0 (2024-04-19): polish Add sample telemetry fixture and clean-stream analyzer tests implementation notes in DEVLOG
- v0.13.0 (2025-11-20): Add sample telemetry fixture and clean-stream analyzer tests
- v0.14.0 (2025-12-02): tighten Add tests for gap burst clock regression and invalid rows implementation notes in DEVLOG
- v0.15.0 (2026-09-14): Add tests for gap burst clock regression and invalid rows
- v0.16.0 (2026-09-16): capture Harden analyzer config validation and strict metadata parsing implementation notes in DEVLOG
- v0.17.0 (2026-09-23): summarize Harden analyzer config validation and strict metadata parsing implementation notes in DEVLOG

## Next milestone
- v0.18.0: Harden analyzer config validation and strict metadata parsing
