from launch import LaunchDescription
from launch_ros.actions import Node
import os

def generate_launch_description():
    env_vars = os.environ.copy()
    return LaunchDescription([
        Node(
            package='tts_espeak_cli',
            executable='tts_espeak_cli_node',
            name='tts_espeak_cli',
            output='screen',
            parameters=[{
                'voice': 'pt-br',
                'rate': 180,
                'pitch': 50,
                'gap_ms': 150
            }],
            env=env_vars
        )
    ])
from launch import LaunchDescription
from launch_ros.actions import Node
import os

def generate_launch_description():
    # herda env, mas remove LD_LIBRARY_PATH para evitar conflito com Piper
    env_vars = os.environ.copy()
    env_vars.pop('LD_LIBRARY_PATH', None)

    return LaunchDescription([
        Node(
            package='tts_espeak_cli',
            executable='tts_espeak_cli_node',
            name='tts_espeak_cli',
            output='screen',
            parameters=[{
                'voice': 'pt-br',
                'rate': 180,
                'pitch': 50,
                'gap_ms': 150
            }],
            env=env_vars
        )
    ])
from launch import LaunchDescription
from launch_ros.actions import Node
import os

def generate_launch_description():
    env_vars = os.environ.copy()

    # MANTÉM libs do ROS, mas remove caminhos do Piper que causam conflito
    ld = env_vars.get('LD_LIBRARY_PATH', '')
    home = os.path.expanduser('~')
    bad_prefixes = {os.path.join(home, 'bin'), os.path.join(home, 'bin', 'lib')}
    kept = []
    for p in ld.split(':'):
        p = p.strip()
        if not p:
            continue
        # filtra fora ~/bin e ~/bin/lib
        if any(p == bp or p.startswith(bp + os.sep) for bp in bad_prefixes):
            continue
        kept.append(p)
    env_vars['LD_LIBRARY_PATH'] = ':'.join(kept)

    return LaunchDescription([
        Node(
            package='tts_espeak_cli',
            executable='tts_espeak_cli_node',
            name='tts_espeak_cli',
            output='screen',
            parameters=[{
                'voice': 'pt-br',
                'rate': 180,
                'pitch': 50,
                'gap_ms': 150
            }],
            env=env_vars
        )
    ])
