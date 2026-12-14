import contextlib
import io
import json
import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import bag_anomaly_digest
from bag_anomaly_digest.analyzer import analyze_events
from bag_anomaly_digest.cli import main
from bag_anomaly_digest.readers import digest_bag_metadata, read_bag_metadata

class EdgeCaseTests(unittest.TestCase):
    def test_invalid_analyzer_configs(self):
        events = [{"t": 0.0, "topic": "/a"}]
        bad_configs = ({"unknown": 1}, {"silence_gap_s": 0}, {"critical_gap_s": 1.0, "silence_gap_s": 2.0},
                       {"burst_events": 1}, {"burst_window_s": -1}, {"burst_events": 16.0})
        for bad in bad_configs:
            with self.assertRaises(ValueError):
                analyze_events(events, bad)

    def test_non_dict_and_bool_events_are_invalid(self):
        events = ["bad", {"t": True, "topic": "/a"}, {"t": 1.0, "topic": 123}, {"t": 2.0, "topic": "/a"}]
        report = analyze_events(events)
        self.assertEqual(report["event_count"], 1)
        self.assertEqual(report["invalid_count"], 3)
        self.assertEqual(report["anomalies"][0]["kind"], "invalid_events")

    def test_metadata_hardening(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "bad.yaml"
            path.write_text("rosbag2_bagfile_information:\n  duration:\n    nanoseconds: -5\n  topics_with_message_count:\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                read_bag_metadata(path)
            path.write_text("rosbag2_bagfile_information:\n  duration:\n    nanoseconds: 1000000000\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                read_bag_metadata(path)
            with self.assertRaises(ValueError):
                digest_bag_metadata({"duration_s": 1.0, "topics": []}, high_rate_hz=0)
            with self.assertRaises(ValueError):
                digest_bag_metadata({"duration_s": -1.0, "topics": []})

    def test_cli_error_and_report_out(self):
        with tempfile.TemporaryDirectory() as tmp:
            code = main([str(pathlib.Path(tmp) / "missing.jsonl")])
            self.assertEqual(code, 1)
            out = pathlib.Path(tmp) / "nested" / "report.json"
            with contextlib.redirect_stdout(io.StringIO()) as buf:
                code = main([str(ROOT / "tests" / "sample_events.jsonl"), "--report-out", str(out)])
            self.assertEqual(code, 0)
            self.assertEqual(json.loads(out.read_text(encoding="utf-8"))["health"], "warning")
            self.assertEqual(json.loads(buf.getvalue())["health"], "warning")

    def test_critical_stream_cli_exit_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "critical.jsonl"
            path.write_text('{"t": 0, "topic": "/a"}\n{"t": 5, "topic": "/a"}\n{"t": 1, "topic": "/a"}\n', encoding="utf-8")
            with contextlib.redirect_stdout(io.StringIO()):
                code = main([str(path)])
            self.assertEqual(code, 2)

    def test_package_version_is_released(self):
        self.assertEqual(bag_anomaly_digest.__version__, "1.0.0")
