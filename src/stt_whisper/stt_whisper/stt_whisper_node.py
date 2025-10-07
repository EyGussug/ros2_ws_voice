import queue, threading, time
import numpy as np
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import sounddevice as sd
from faster_whisper import WhisperModel

def vad_energy(samples: np.ndarray, thresh: float) -> bool:
    rms = float(np.sqrt(np.mean(samples**2))) if samples.size else 0.0
    return rms > thresh

class WhisperSTTNode(Node):
    def __init__(self):
        super().__init__('stt_whisper')

        # Parâmetros
        self.declare_parameter('model_size', 'medium')   # base/small/medium/large-v3
        self.declare_parameter('device', 'auto')         # cpu/cuda/auto
        self.declare_parameter('compute_type', 'auto')   # float32/float16/int8_float16/auto
        self.declare_parameter('language', 'pt')         # força PT-BR
        self.declare_parameter('sample_rate', 16000)
        self.declare_parameter('block_ms', 30)
        self.declare_parameter('vad_thresh', 0.01)
        self.declare_parameter('silence_ms_to_cut', 700)
        self.declare_parameter('max_utt_ms', 20000)

        # Ler
        p = self.get_parameter
        self.model_size   = p('model_size').get_parameter_value().string_value
        self.device       = p('device').get_parameter_value().string_value
        self.compute_type = p('compute_type').get_parameter_value().string_value
        self.language     = p('language').get_parameter_value().string_value
        self.sample_rate  = p('sample_rate').get_parameter_value().integer_value
        self.block_ms     = p('block_ms').get_parameter_value().integer_value
        self.vad_thresh   = p('vad_thresh').get_parameter_value().double_value
        self.silence_ms   = p('silence_ms_to_cut').get_parameter_value().integer_value
        self.max_utt_ms   = p('max_utt_ms').get_parameter_value().integer_value

        # Pub
        self.pub = self.create_publisher(String, '/rasa/user_text', 10)

        # Modelo
        self.get_logger().info(f'Carregando Whisper {self.model_size} device={self.device} compute={self.compute_type}')
        self.model = WhisperModel(self.model_size, device=self.device, compute_type=self.compute_type)

        # Áudio
        self.audio_q = queue.Queue()
        self.stop_evt = threading.Event()
        self.t_listen = threading.Thread(target=self._listen, daemon=True)
        self.t_proc   = threading.Thread(target=self._process, daemon=True)
        self.t_listen.start()
        self.t_proc.start()
        self.get_logger().info('STT pronto. Fale em PT-BR…')

    def _callback(self, indata, frames, time_info, status):
        self.audio_q.put(indata.copy())

    def _listen(self):
        blocksize = int(self.sample_rate * (self.block_ms/1000))
        with sd.InputStream(samplerate=self.sample_rate, channels=1, dtype='float32',
                            blocksize=blocksize, callback=self._callback):
            while not self.stop_evt.is_set():
                time.sleep(0.01)

    def _process(self):
        buf = []
        collecting = False
        silence = 0
        utt_ms = 0

        while not self.stop_evt.is_set():
            try:
                data = self.audio_q.get(timeout=0.1).flatten()
            except queue.Empty:
                continue

            speaking = vad_energy(data, self.vad_thresh)

            if speaking and not collecting:
                collecting = True
                buf = []
                silence = 0
                utt_ms = 0

            if collecting:
                buf.append(data.copy())
                utt_ms += self.block_ms
                if speaking:
                    silence = 0
                else:
                    silence += self.block_ms

                if silence >= self.silence_ms or utt_ms >= self.max_utt_ms:
                    self._transcribe(np.concatenate(buf) if buf else np.array([], dtype=np.float32))
                    collecting = False
                    buf = []
                    silence = 0
                    utt_ms = 0

    def _transcribe(self, audio: np.ndarray):
        if audio.size == 0:
            return
        segments, info = self.model.transcribe(
            audio.astype(np.float32),
            language=self.language,
            task='transcribe',
            beam_size=5,
            vad_filter=False,
            temperature=0.0
        )
        text = ''.join(s.text for s in segments).strip()
        if text:
            self.pub.publish(String(data=text))
            self.get_logger().info(f'Transcrito: "{text}"')

    def destroy_node(self):
        self.stop_evt.set()
        super().destroy_node()

def main():
    rclpy.init()
    node = WhisperSTTNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()
