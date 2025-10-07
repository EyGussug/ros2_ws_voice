import re, subprocess, queue, threading
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

def clean_markdown(text: str) -> str:
    t = text.replace('**', '')
    t = re.sub(r'^\s*-\s*', '', t, flags=re.MULTILINE)
    t = t.replace('…', '...')
    return t.strip()

def split_sentences(text: str):
    text = clean_markdown(text)
    parts = re.split(r'(?<=[\.\!\?])\s+|\n+', text)
    return [p.strip() for p in parts if p.strip()]

class TtsEspeakCLI(Node):
    def __init__(self):
        super().__init__('tts_espeak_cli')
        self.declare_parameter('voice', 'pt-br')
        self.declare_parameter('rate', 180)
        self.declare_parameter('pitch', 50)
        self.declare_parameter('gap_ms', 150)

        self.voice = self.get_parameter('voice').get_parameter_value().string_value
        self.rate  = self.get_parameter('rate').get_parameter_value().integer_value
        self.pitch = self.get_parameter('pitch').get_parameter_value().integer_value
        self.gap   = self.get_parameter('gap_ms').get_parameter_value().integer_value

        self.q = queue.Queue()
        self.sub = self.create_subscription(String, '/rasa/response', self._on_msg, 10)
        self.worker = threading.Thread(target=self._loop, daemon=True)
        self.worker.start()
        self.get_logger().info(f"TTS via espeak-ng pronto (voice={self.voice}, rate={self.rate}, pitch={self.pitch}).")

    def _on_msg(self, msg: String):
        txt = (msg.data or '').strip()
        if not txt:
            return
        for part in split_sentences(txt):
            self.q.put(part)

    def _say(self, text: str):
        cmd = ['espeak-ng', '-v', self.voice, '-s', str(self.rate), '-p', str(self.pitch), text]
        try:
            subprocess.run(cmd, check=True)
        except Exception as e:
            self.get_logger().error(f'Erro espeak-ng: {e}')

    def _loop(self):
        while rclpy.ok():
            part = self.q.get()
            self._say(part)
            if self.gap > 0:
                try:
                    subprocess.run(['sleep', str(self.gap/1000.0)])
                except Exception:
                    pass

def main():
    rclpy.init()
    n = TtsEspeakCLI()
    try:
        rclpy.spin(n)
    except KeyboardInterrupt:
        pass
    n.destroy_node()
    rclpy.shutdown()
