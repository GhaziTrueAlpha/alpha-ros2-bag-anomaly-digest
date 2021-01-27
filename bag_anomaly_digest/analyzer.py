"""Pure telemetry anomaly analysis for JSONL events and bag samples."""
from collections import defaultdict
import math

DEFAULT_CONFIG = {
    "silence_gap_s": 2.0,
    "critical_gap_s": 10.0,
    "burst_events": 16,
    "burst_window_s": 1.0,
}

def analyze_events(events, config=None):
    cfg = dict(DEFAULT_CONFIG)
    cfg.update(config or {})
    clean = []
    invalid = 0
    for ev in events:
        try:
            t = float(ev["t"])
            topic = str(ev["topic"])
        except (KeyError, TypeError, ValueError):
            invalid += 1
            continue
        if not math.isfinite(t) or not topic or t < 0:
            invalid += 1
            continue
        clean.append((t, topic))
    anomalies = []
    if invalid:
        anomalies.append({"kind": "invalid_events", "severity": "warning", "count": invalid})
    if not clean:
        return {"event_count": 0, "invalid_count": invalid, "topic_count": 0,
                "duration_s": 0.0, "health": "warning" if invalid else "ok",
                "anomalies": anomalies, "topic_stats": {}}
    regressions = []
    prev = clean[0][0]
    for t, topic in clean[1:]:
        if t < prev - 0.05:
            regressions.append((topic, prev - t, t))
        prev = t
    if regressions:
        worst = max(regressions, key=lambda row: row[1])
        anomalies.append({"kind": "clock_regression", "severity": "critical", "topic": "*",
                          "count": len(regressions), "max_backstep_s": round(worst[1], 3),
                          "at_s": round(worst[2], 3)})
    by_topic = defaultdict(list)
    for t, topic in clean:
        by_topic[topic].append(t)
    times_all = [t for t, _ in clean]
    health = "critical" if any(a["severity"] == "critical" for a in anomalies) else ("warning" if anomalies else "ok")
    return {"event_count": len(clean), "invalid_count": invalid, "topic_count": len(by_topic),
            "duration_s": round(max(times_all) - min(times_all), 3), "health": health,
            "anomalies": anomalies,
            "topic_stats": {topic: {"count": len(times)} for topic, times in sorted(by_topic.items())}}
