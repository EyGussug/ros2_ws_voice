import os, requests
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class RasaBridge(Node):
    def __init__(self):
        super().__init__('rasa_bridge')
        self.declare_parameter('rasa_url', os.environ.get('RASA_URL', 'http://localhost:5005/webhooks/rest/webhook'))
        self.rasa_url = self.get_parameter('rasa_url').get_parameter_value().string_value
        self.sub = self.create_subscription(String, '/rasa/user_text', self.on_user_text, 10)
        self.pub = self.create_publisher(String, '/rasa/response', 10)
        self.get_logger().info(f'RASA_URL = {self.rasa_url}')

    def on_user_text(self, msg: String):
        txt = msg.data.strip()
        if not txt:
            return
        try:
            r = requests.post(self.rasa_url, json={"sender":"ros2","message":txt}, timeout=8)
            r.raise_for_status()
            data = r.json() if r.text.strip() else []
            outs = [d.get('text','') for d in data if isinstance(d, dict) and d.get('text')]
            resp = "\n".join(outs) if outs else "(sem resposta)"
        except Exception as e:
            resp = f"(erro ao falar com Rasa: {e})"
        self.pub.publish(String(data=resp))
        self.get_logger().info(f'Rasa → {resp}')

def main():
    rclpy.init()
    node = RasaBridge()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()
