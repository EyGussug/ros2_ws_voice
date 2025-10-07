from setuptools import setup
package_name = 'rasa_bridge'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', ['launch/rasa_bridge.launch.py']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='gustachettos',
    maintainer_email='gustachettos@todo.todo',
    description='Simple Rasa <-> ROS2 bridge',
    license='MIT',
    entry_points={'console_scripts': ['rasa_bridge_node = rasa_bridge.rasa_bridge_node:main']},
)
