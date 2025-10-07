from launch import LaunchDescription
from launch_ros.actions import Node
import os

def generate_launch_description():
    venv = os.path.expanduser('~/ros2_ws/.venv')
    venv_site = os.path.join(venv, 'lib', 'python3.10', 'site-packages')
    venv_bin  = os.path.join(venv, 'bin')

    env_vars = os.environ.copy()
    env_vars['PYTHONPATH'] = venv_site + (':' + env_vars['PYTHONPATH'] if 'PYTHONPATH' in env_vars else '')
    env_vars['PATH']       = venv_bin + ':' + env_vars['PATH']

    return LaunchDescription([
        Node(
            package='stt_whisper',
            executable='stt_whisper_node',
            name='stt_whisper',
            output='screen',
            parameters=[{
                'model_size': 'medium',
                'device': 'auto',
                'compute_type': 'auto',
                'language': 'pt',
                'sample_rate': 16000,
                'block_ms': 30,
                'vad_thresh': 0.01,
                'silence_ms_to_cut': 700,
                'max_utt_ms': 20000
            }],
            env=env_vars
        )
    ])
