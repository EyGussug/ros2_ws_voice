from setuptools import setup
package_name = 'tts_espeak_cli'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', ['launch/tts_espeak_cli.launch.py']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='gustachettos',
    maintainer_email='gustachettos@todo.todo',
    description='ROS2 TTS chamando espeak-ng (PT-BR) via CLI',
    license='MIT',
    entry_points={'console_scripts': ['tts_espeak_cli_node = tts_espeak_cli.tts_espeak_cli_node:main']},
)
