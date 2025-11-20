import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from bag_anomaly_digest.analyzer import analyze_events
from bag_anomaly_digest.readers import read_jsonl

class AnalyzerBasicsTests(unittest.TestCase):
    def test_clean_stream_is_ok(self):
        events = [{"t": i * 0.1, "topic": "/odom"} for i in range(10)]
        report = analyze_events(events)
        self.assertEqual(report["health"], "ok")
        self.assertEqual(report["anomalies"], [])
        self.assertEqual(report["event_count"], 10)
        self.assertEqual(report["duration_s"], 0.9)

    def test_sample_fixture_reports_gap_and_burst(self):
        events = read_jsonl(ROOT / "tests" / "sample_events.jsonl")
        report = analyze_events(events)
        self.assertEqual(report["health"], "warning")
        kinds = [a["kind"] for a in report["anomalies"]]
        self.assertIn("silence_gap", kinds)
        self.assertIn("burst", kinds)
        self.assertEqual(report["topic_stats"]["/camera"]["max_burst_count"], 16)
