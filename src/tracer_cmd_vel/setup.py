from setuptools import find_packages, setup
package_name = 'tracer_cmd_vel'
setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='yigit',
    maintainer_email='yigitoturak@gmail.com',
    description='cmd_vel publisher',
    license='MIT',
    entry_points={'console_scripts': [
        'cmd_vel_pub = tracer_cmd_vel.cmd_vel_pub:main',
    ]},
)
