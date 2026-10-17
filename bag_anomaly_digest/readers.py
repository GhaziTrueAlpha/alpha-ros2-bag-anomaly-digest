"""Readers for JSONL telemetry streams and rosbag2 metadata.yaml files."""
import json
import math
import pathlib
import re

def read_jsonl(path):
    events = []
    with pathlib.Path(path).open(encoding="utf-8") as fh:
        for raw in fh:
            raw = raw.strip()
            if not raw:
                continue
            try:
                item = json.loads(raw)
            except json.JSONDecodeError:
                item = {}
            events.append(item if isinstance(item, dict) else {})
    return events

def read_bag_metadata(path):
    text = pathlib.Path(path).read_text(encoding="utf-8")
    if "topics_with_message_count:" not in text:
        raise ValueError("missing topics_with_message_count")
    duration = re.search(r"duration:\s*\n\s+nanoseconds:\s*(-?\d+)", text)
    if not duration:
        raise ValueError("missing duration.nanoseconds")
    nanoseconds = int(duration.group(1))
    if nanoseconds < 0:
        raise ValueError("negative bag duration")
    pattern = re.compile(r"-\s+topic_metadata:\s*\n\s+name:\s*(\S+)\s*\n\s+type:\s*(\S+).*?\n\s+message_count:\s*(\d+)", re.S)
    topics = []
    for raw_name, raw_type, raw_count in pattern.findall(text):
        name = raw_name.strip("\"'")
        if not name.startswith("/"):
            raise ValueError("invalid topic name in metadata: " + name)
        count = int(raw_count)
        if count < 0:
            raise ValueError("negative message count for " + name)
        topics.append({"name": name, "type": raw_type.strip("\"'"), "count": count})
    return {"duration_s": nanoseconds / 1e9, "topics": topics}

def digest_bag_metadata(meta, high_rate_hz=100.0):
    if isinstance(high_rate_hz, bool) or not isinstance(high_rate_hz, (int, float)) or not math.isfinite(high_rate_hz) or high_rate_hz <= 0:
        raise ValueError("high_rate_hz must be a positive number")
    duration = float(meta.get("duration_s", 0.0))
    if not math.isfinite(duration) or duration < 0:
        raise ValueError("duration_s must be non-negative and finite")
    topics = []
    anomalies = []
    for item in meta.get("topics", []):
        count = int(item.get("count", 0))
        rate = round(count / duration, 2) if duration > 0 else 0.0
        topics.append({"name": item["name"], "type": item.get("type", ""), "count": count, "rate_hz": rate})
        if count == 0:
            anomalies.append({"kind": "empty_topic", "severity": "warning", "topic": item["name"]})
        elif duration > 0 and rate >= high_rate_hz:
            anomalies.append({"kind": "high_rate", "severity": "warning", "topic": item["name"], "rate_hz": rate})
    if not topics:
        anomalies.append({"kind": "empty_bag", "severity": "warning"})
    return {"source": "rosbag2_metadata", "duration_s": round(duration, 3),
            "message_count": sum(t["count"] for t in topics), "topic_count": len(topics),
            "health": "warning" if anomalies else "ok", "anomalies": anomalies, "topics": topics}
