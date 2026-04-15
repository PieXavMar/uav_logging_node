from setuptools import setup

package_name = 'uav_data_logging_node'

setup(
    name=package_name,
    version='0.0.1',
    packages=[package_name],
    data_files=[
        (
            'share/ament_index/resource_index/packages',
            ['resource/' + package_name]
        ),
        (
            'share/' + package_name,
            ['package.xml']
        ),
        (
            'share/' + package_name + '/launch',
            ['launch/logging_launch.py']
        ),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='your_name',
    description='UAV and UGV mission data logging node',
    license='MIT',
    entry_points={
        'console_scripts': [
            'logging_node = uav_data_logging_node.logging_node:main',
        ],
    },
)