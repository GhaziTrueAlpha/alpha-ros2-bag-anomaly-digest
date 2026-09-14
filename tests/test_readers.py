import json
import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from bag_anomaly_digest.analyzer import analyze_events
from bag_anomaly_digest.readers import digest_bag_metadata, read_bag_metadata, read_jsonl

METADATA = """rosbag2_bagfile_information:
  version: 5
  duration:
    nanoseconds: 2000000000
  topics_with_message_count:
    - topic_metadata:
        name: /odom
        type: nav_msgs/msg/Odometry
        serialization_format: cdr
      message_count: 10
    - topic_metadata:
        name: /camera
        type: sensor_msgs/msg/Image
        serialization_format: cdr
      message_count: 900
"""

class ReaderTests(unittest.TestCase):
    def test_jsonl_marks_bad_lines_invalid(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "events.jsonl"
            path.write_text('{"t": 0.0, "topic": "/a"}\nnot-json\n[1, 2]\n', encoding="utf-8")
            events = read_jsonl(path)
            self.assertEqual(len(events), 3)
            self.assertEqual(events[1], {})
            report = analyze_events(events)
            self.assertEqual(report["invalid_count"], 2)
            self.assertEqual(report["event_count"], 1)

    def test_metadata_parser_and_high_rate_digest(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "metadata.yaml"
            path.write_text(METADATA, encoding="utf-8")
            meta = read_bag_metadata(path)
            self.assertAlmostEqual(meta["duration_s"], 2.0)
            self.assertEqual(len(meta["topics"]), 2)
            report = digest_bag_metadata(meta, high_rate_hz=100.0)
            self.assertEqual(report["health"], "warning")
            self.assertEqual(report["message_count"], 910)
            self.assertEqual(report["topics"][1]["rate_hz"], 450.0)
            self.assertEqual(report["anomalies"][0]["kind"], "high_rate")
            self.assertEqual(report["anomalies"][0]["topic"], "/camera")

    def test_empty_bag_metadata_warns(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "metadata.yaml"
            path.write_text("rosbag2_bagfile_information:\n  duration:\n    nanoseconds: 0\n  topics_with_message_count: []\n", encoding="utf-8")
            meta = read_bag_metadata(path)
            report = digest_bag_metadata(meta)
            self.assertEqual(meta["topics"], [])
            self.assertEqual(report["health"], "warning")
            self.assertEqual(report["anomalies"][0]["kind"], "empty_bag")
