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
        self.declare_parameter("window_events", 500)
        self.declare_parameter("min_events", 20)
        self.declare_parameter("silence_gap_s", DEFAULT_CONFIG["silence_gap_s"])
        self.declare_parameter("critical_gap_s", DEFAULT_CONFIG["critical_gap_s"])
        self.declare_parameter("burst_events", DEFAULT_CONFIG["burst_events"])
        self.declare_parameter("burst_window_s", DEFAULT_CONFIG["burst_window_s"])
        self._events = deque(maxlen=int(self.get_parameter("window_events").value))
        self._dirty = False
        self._sub = self.create_subscription(String, "telemetry_events", self._on_event, 50)
        self._pub = self.create_publisher(String, "bag_anomaly_digest/report", 10)
        self._timer = self.create_timer(1.0, self._flush)
        self.get_logger().info("bag_anomaly_digest ready")

    def _on_event(self, msg):
        try:
            payload = json.loads(msg.data)
        except (json.JSONDecodeError, TypeError):
            payload = {}
        self._events.append(payload if isinstance(payload, dict) else {})
        self._dirty = True

    def _flush(self):
        if not self._dirty or len(self._events) < int(self.get_parameter("min_events").value):
            return
        cfg = {"silence_gap_s": float(self.get_parameter("silence_gap_s").value),
               "critical_gap_s": float(self.get_parameter("critical_gap_s").value),
               "burst_events": int(self.get_parameter("burst_events").value),
               "burst_window_s": float(self.get_parameter("burst_window_s").value)}
        report = analyze_events(list(self._events), cfg)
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
