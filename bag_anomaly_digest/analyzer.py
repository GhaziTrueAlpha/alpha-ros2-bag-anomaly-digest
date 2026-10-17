"""Pure telemetry anomaly analysis for JSONL events and bag samples."""
from collections import defaultdict
import math

DEFAULT_CONFIG = {
    "silence_gap_s": 2.0,
    "critical_gap_s": 10.0,
    "burst_events": 16,
    "burst_window_s": 1.0,
}

def _validated_config(config):
    cfg = dict(DEFAULT_CONFIG)
    overrides = config or {}
    unknown = sorted(key for key in overrides if key not in DEFAULT_CONFIG)
    if unknown:
        raise ValueError("unknown analyzer config keys: " + ", ".join(unknown))
    cfg.update(overrides)
    for key in ("silence_gap_s", "critical_gap_s", "burst_window_s"):
        value = cfg[key]
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
            raise ValueError(key + " must be a positive number")
    if isinstance(cfg["burst_events"], bool) or not isinstance(cfg["burst_events"], int) or cfg["burst_events"] < 2:
        raise ValueError("burst_events must be an integer >= 2")
    if cfg["critical_gap_s"] < cfg["silence_gap_s"]:
        raise ValueError("critical_gap_s must be >= silence_gap_s")
    return cfg

def analyze_events(events, config=None):
    cfg = _validated_config(config)
    clean = []
    invalid = 0
    for ev in events:
        if not isinstance(ev, dict):
            invalid += 1
            continue
        raw_t = ev.get("t")
        topic = ev.get("topic")
        if isinstance(raw_t, bool) or not isinstance(topic, str):
            invalid += 1
            continue
        try:
            t = float(raw_t)
        except (TypeError, ValueError):
            invalid += 1
            continue
        topic = topic.strip()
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
    stats = {}
    for topic, times in sorted(by_topic.items()):
        times.sort()
        max_gap = 0.0
        gap_at = 0.0
        for a, b in zip(times, times[1:]):
            if b - a > max_gap:
                max_gap = b - a
                gap_at = a
        max_burst = 0
        burst_at = 0.0
        left = 0
        for right, t in enumerate(times):
            while t - times[left] > cfg["burst_window_s"]:
                left += 1
            count = right - left + 1
            if count > max_burst:
                max_burst = count
                burst_at = times[left]
        stats[topic] = {"count": len(times), "max_gap_s": round(max_gap, 3), "max_burst_count": max_burst}
        if len(times) >= 2 and max_gap > cfg["silence_gap_s"]:
            severity = "critical" if max_gap >= cfg["critical_gap_s"] else "warning"
            anomalies.append({"kind": "silence_gap", "severity": severity, "topic": topic,
                              "gap_s": round(max_gap, 3), "at_s": round(gap_at, 3)})
        if max_burst >= cfg["burst_events"]:
            anomalies.append({"kind": "burst", "severity": "warning", "topic": topic,
                              "events": max_burst, "window_s": cfg["burst_window_s"],
                              "at_s": round(burst_at, 3)})
    times_all = [t for t, _ in clean]
    health = "critical" if any(a["severity"] == "critical" for a in anomalies) else ("warning" if anomalies else "ok")
    anomalies.sort(key=lambda a: (0 if a["severity"] == "critical" else 1 if a["severity"] == "warning" else 2, a.get("at_s", -1)))
    return {"event_count": len(clean), "invalid_count": invalid, "topic_count": len(by_topic),
            "duration_s": round(max(times_all) - min(times_all), 3), "health": health,
            "anomalies": anomalies, "topic_stats": stats}
