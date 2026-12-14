# ROS 2 Bag Anomaly Digest Node

Field teams discover silent rosbag failures only after a test when gaps, topic floods, and clock jumps have already spoiled the data. This package analyzes JSONL event streams or rosbag2 metadata offline, ranks anomalies by severity, and runs as an rclpy node that publishes concise live digests.

**Stack:** Robotics - ROS 2  
**Edition:** Public  
**Maintainer:** Alpha Insiders

## Features
- Clock-regression, silence-gap, burst-rate, and invalid-row detection in one analyzer
- Offline CLI for JSONL telemetry and rosbag2 metadata.yaml rate audits with clear exit codes
- rclpy node with bounded rolling window, batched JSON input support, and parameter validation
- Sample telemetry fixture plus analyzer, reader, CLI, and edge-case unit tests

## Quick start
```bash
Build with colcon build --packages-select bag_anomaly_digest, launch with ros2 launch bag_anomaly_digest digest.launch.py, and publish JSON events on telemetry_events. Offline: python3 -m bag_anomaly_digest.cli tests/sample_events.jsonl and python3 -m unittest discover -s tests.
```

## Project layout
- `CHANGELOG.md`
- `LICENSE`
- `README.md`
- `VERSION`
- `bag_anomaly_digest/__init__.py`
- `bag_anomaly_digest/analyzer.py`
- `bag_anomaly_digest/cli.py`
- `bag_anomaly_digest/readers.py`
- `bag_anomaly_digest/summarizer_node.py`
- `docs/DEVLOG.md`
- `launch/digest.launch.py`
- `package.xml`
- `resource/bag_anomaly_digest`
- `setup.cfg`
- `setup.py`
- `tests/sample_events.jsonl`
- `tests/test_analyzer.py`
- `tests/test_edge_cases.py`
- `tests/test_readers.py`

## Versioning
This repository follows a versioned commit timeline: each commit in the history records a concrete milestone, starting from 0.1.0 up to v1.0.0. See `CHANGELOG.md` for the full release timeline.

## License
MIT © 2026 Alpha Insiders
