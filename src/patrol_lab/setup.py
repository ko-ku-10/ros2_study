from glob import glob

from setuptools import find_packages, setup


setup(
    name='patrol_lab',
    version='1.0.0',
    packages=find_packages(),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/patrol_lab']),
        ('share/patrol_lab', ['package.xml']),
        ('share/patrol_lab/launch', glob('launch/*.launch.py')),
        ('share/patrol_lab/config', glob('config/*.yaml')),
        ('share/patrol_lab/urdf', glob('urdf/*.urdf')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    description='Terminal-based simulator and ROS 2 patrol exercises.',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'simulator = patrol_lab.simulator:main',
            'controller = patrol_lab.controller:main',
            'route = patrol_lab.route:main',
            'dashboard = patrol_lab.dashboard:main',
            'distance_csv = patrol_lab.distance_csv:main',
            'range_talker = patrol_lab.range_demo:talker_main',
            'range_listener = patrol_lab.range_demo:listener_main',
        ],
    },
)
