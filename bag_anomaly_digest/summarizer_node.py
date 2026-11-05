"""ROS 2 node that digests a rolling window of telemetry events."""
import json
from collections import deque
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from bag_anomaly_digest.analyzer import DEFAULT_CONFIG, analyze_events

class BagAnomalyDigest(Node):
    def __init__(self):
        super().__init__("bag_anomaly_digest")
        defaults = {
            "window_events": 500,
            "min_events": 20,
            "publish_period_s": 1.0,
            "silence_gap_s": DEFAULT_CONFIG["silence_gap_s"],
            "critical_gap_s": DEFAULT_CONFIG["critical_gap_s"],
            "burst_events": DEFAULT_CONFIG["burst_events"],
            "burst_window_s": DEFAULT_CONFIG["burst_window_s"],
        }
        for name, value in defaults.items():
            self.declare_parameter(name, value)
        window = int(self.get_parameter("window_events").value)
        min_events = int(self.get_parameter("min_events").value)
        period = float(self.get_parameter("publish_period_s").value)
        if window < 10:
            self.get_logger().warn("window_events below 10; using 10")
            window = 10
        self._min_events = max(1, min(min_events, window))
        period = period if period > 0.0 else 1.0
        self._events = deque(maxlen=window)
        self._dirty = False
        self._sub = self.create_subscription(String, "telemetry_events", self._on_event, 50)
        self._pub = self.create_publisher(String, "bag_anomaly_digest/report", 10)
        self._timer = self.create_timer(period, self._flush)
        self.get_logger().info("bag_anomaly_digest ready window=" + str(window))

    def _on_event(self, msg):
        try:
            payload = json.loads(msg.data)
        except (json.JSONDecodeError, TypeError):
            payload = {}
        if isinstance(payload, dict) and isinstance(payload.get("events"), list):
            for item in payload["events"]:
                self._events.append(item if isinstance(item, dict) else {})
        else:
            self._events.append(payload if isinstance(payload, dict) else {})
        self._dirty = True

    def _config(self):
        return {
            "silence_gap_s": float(self.get_parameter("silence_gap_s").value),
            "critical_gap_s": float(self.get_parameter("critical_gap_s").value),
            "burst_events": int(self.get_parameter("burst_events").value),
            "burst_window_s": float(self.get_parameter("burst_window_s").value),
        }

    def _flush(self):
        if not self._dirty or len(self._events) < self._min_events:
            return
        try:
            report = analyze_events(list(self._events), self._config())
        except ValueError as exc:
            self.get_logger().error("invalid digest configuration: " + str(exc))
            self._dirty = False
            return
        report["window_limited"] = len(self._events) == self._events.maxlen
        out = String()
        out.data = json.dumps(report, sort_keys=True)
        self._pub.publish(out)
        self._dirty = False
        self.get_logger().info("digest health=" + report["health"] + " anomalies=" + str(len(report["anomalies"])))

def main(args=None):
    rclpy.init(args=args)
    node = BagAnomalyDigest()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

if __name__ == "__main__":
    main()
