"""Offline CLI for JSONL telemetry and rosbag2 metadata anomaly digests."""
import argparse
import json
import pathlib
import sys

from bag_anomaly_digest.analyzer import DEFAULT_CONFIG, analyze_events
from bag_anomaly_digest.readers import digest_bag_metadata, read_bag_metadata, read_jsonl

def build_parser():
    parser = argparse.ArgumentParser(description="Digest telemetry anomalies from JSONL events or rosbag2 metadata.yaml.")
    parser.add_argument("input", help="JSONL event file or rosbag2 metadata YAML")
    parser.add_argument("--report-out", help="write the JSON report to this path")
    parser.add_argument("--silence-gap", type=float, default=DEFAULT_CONFIG["silence_gap_s"])
    parser.add_argument("--critical-gap", type=float, default=DEFAULT_CONFIG["critical_gap_s"])
    parser.add_argument("--burst-events", type=int, default=DEFAULT_CONFIG["burst_events"])
    parser.add_argument("--burst-window", type=float, default=DEFAULT_CONFIG["burst_window_s"])
    parser.add_argument("--high-rate", type=float, default=100.0, help="metadata mode warning rate in Hz")
    return parser

def run_digest(args):
    if pathlib.Path(args.input).suffix.lower() in (".yaml", ".yml"):
        return digest_bag_metadata(read_bag_metadata(args.input), high_rate_hz=args.high_rate)
    cfg = {"silence_gap_s": args.silence_gap, "critical_gap_s": args.critical_gap,
           "burst_events": args.burst_events, "burst_window_s": args.burst_window}
    return analyze_events(read_jsonl(args.input), cfg)

def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        report = run_digest(args)
    except (OSError, ValueError) as exc:
        print("bag_anomaly_digest error: " + str(exc), file=sys.stderr)
        return 1
    text = json.dumps(report, indent=2, sort_keys=True)
    if args.report_out:
        out = pathlib.Path(args.report_out)
        try:
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(text + "\n", encoding="utf-8")
        except OSError as exc:
            print("cannot write report: " + str(exc), file=sys.stderr)
            return 1
    print(text)
    return 0 if report["health"] != "critical" else 2

if __name__ == "__main__":
    sys.exit(main())
