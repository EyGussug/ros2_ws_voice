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
    # valor padrão (pode sobrescrever via env na hora de lançar)
    env_vars.setdefault('RASA_URL', 'http://localhost:5005/webhooks/rest/webhook')

    return LaunchDescription([
        Node(
            package='rasa_bridge',
            executable='rasa_bridge_node',
            name='rasa_bridge',
            output='screen',
            parameters=[{'rasa_url': env_vars['RASA_URL']}],
            env=env_vars
        )
    ])
