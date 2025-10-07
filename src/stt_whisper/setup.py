from setuptools import setup

package_name = 'stt_whisper'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', ['launch/stt_whisper.launch.py']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='gustachettos',
    maintainer_email='gustachettos@todo.todo',
    description='ROS2 STT using faster-whisper (PT-BR)',
    license='MIT',
    entry_points={
        'console_scripts': [
            'stt_whisper_node = stt_whisper.stt_whisper_node:main',
        ],
    },
)
