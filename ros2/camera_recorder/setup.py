from setuptools import setup

package_name = 'camera_recorder'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Pouria Shafieiyoun',
    maintainer_email='pshafiei@students.uni-mainz.de',
    description='Saves frames of the robot head camera for the training dataset',
    license='AGPL-3.0-only',
    entry_points={
        'console_scripts': [
            'camera_recorder = camera_recorder.camera_recorder:main',
        ],
    },
)
