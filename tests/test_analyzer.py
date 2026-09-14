import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from bag_anomaly_digest.analyzer import analyze_events
from bag_anomaly_digest.readers import read_jsonl

class AnalyzerTests(unittest.TestCase):
    def test_clean_stream_is_ok(self):
        events = [{"t": i * 0.1, "topic": "/odom"} for i in range(10)]
        report = analyze_events(events)
        self.assertEqual(report["health"], "ok")
        self.assertEqual(report["anomalies"], [])
        self.assertEqual(report["event_count"], 10)
        self.assertEqual(report["duration_s"], 0.9)

    def test_gap_warning_and_critical_thresholds(self):
        events = [{"t": 0.0, "topic": "/odom"}, {"t": 2.5, "topic": "/odom"}, {"t": 13.0, "topic": "/odom"}]
        report = analyze_events(events)
        self.assertEqual(report["health"], "critical")
        gaps = [a for a in report["anomalies"] if a["kind"] == "silence_gap"]
        self.assertEqual(len(gaps), 2)
        self.assertEqual(gaps[0]["severity"], "critical")
        self.assertEqual(gaps[0]["gap_s"], 10.5)
        self.assertEqual(gaps[1]["severity"], "warning")
        self.assertEqual(report["topic_stats"]["/odom"]["max_gap_s"], 10.5)

    def test_burst_detection_and_custom_window(self):
        events = [{"t": i * 0.05, "topic": "/camera"} for i in range(12)]
        strict = analyze_events(events, {"burst_events": 10, "burst_window_s": 0.5})
        bursts = [a for a in strict["anomalies"] if a["kind"] == "burst"]
        self.assertEqual(len(bursts), 1)
        self.assertEqual(bursts[0]["events"], 11)
        self.assertEqual(strict["topic_stats"]["/camera"]["max_burst_count"], 11)
        relaxed = analyze_events(events, {"burst_events": 20, "burst_window_s": 0.5})
        self.assertEqual(relaxed["health"], "ok")

    def test_clock_regression_is_critical(self):
        events = [{"t": 0.0, "topic": "/a"}, {"t": 1.0, "topic": "/a"},
                  {"t": 0.2, "topic": "/a"}, {"t": 1.2, "topic": "/a"}]
        report = analyze_events(events)
        self.assertEqual(report["health"], "critical")
        anomaly = report["anomalies"][0]
        self.assertEqual(anomaly["kind"], "clock_regression")
        self.assertEqual(anomaly["count"], 1)
        self.assertEqual(anomaly["max_backstep_s"], 0.8)

    def test_invalid_rows_are_counted(self):
        events = [{"t": "bad", "topic": "/a"}, {"t": 1.0, "topic": ""}, {"t": 2.0, "topic": "/a"}]
        report = analyze_events(events)
        self.assertEqual(report["event_count"], 1)
        self.assertEqual(report["invalid_count"], 2)
        self.assertEqual(report["anomalies"][0]["kind"], "invalid_events")
        self.assertEqual(report["health"], "warning")

    def test_sample_fixture_reports_gap_and_burst(self):
        events = read_jsonl(ROOT / "tests" / "sample_events.jsonl")
        report = analyze_events(events)
        self.assertEqual(report["health"], "warning")
        kinds = [a["kind"] for a in report["anomalies"]]
        self.assertIn("silence_gap", kinds)
        self.assertIn("burst", kinds)
        self.assertEqual(report["topic_stats"]["/camera"]["max_burst_count"], 16)
