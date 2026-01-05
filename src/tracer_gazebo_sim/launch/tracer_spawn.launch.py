# tracer_spawn.launch.py
import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, SetEnvironmentVariable
from launch.substitutions import LaunchConfiguration, Command
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    pkg_share = get_package_share_directory('tracer_description')

    # Ana xacro dosyan
    urdf_file = os.path.join(pkg_share, 'urdf', 'tracer_v1.xacro')

    # Sensör eklentisi (RGBD + LiDAR) için default extras dosyası
    urdf_extras_default = os.path.join(
        pkg_share, 'urdf', 'sensors_rgbd_lidar.urdf.xacro'
    )

    # urdf_extras argümanı: gerekirse override edebilirsin,
    # default olarak sensörlü dosyayı kullanacak.
    urdf_extras_arg = DeclareLaunchArgument(
        'urdf_extras',
        default_value=urdf_extras_default
    )

    # xacro komutu: tracer_v1.xacro + urdf_extras:=...
    robot_description = ParameterValue(
        Command([
            'xacro ', urdf_file,
            ' urdf_extras:=', LaunchConfiguration('urdf_extras')
        ]),
        value_type=str
    )

    return LaunchDescription([
        SetEnvironmentVariable(name='GAZEBO_MODEL_PATH', value=pkg_share),

        DeclareLaunchArgument('start_x', default_value='0.0'),
        DeclareLaunchArgument('start_y', default_value='0.0'),
        DeclareLaunchArgument('start_z', default_value='0.0'),
        DeclareLaunchArgument('start_yaw', default_value='0.0'),
        DeclareLaunchArgument('robot_name', default_value='tracer'),

        urdf_extras_arg,

        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            name='robot_state_publisher',
            output='screen',
            parameters=[{
                'use_sim_time': True,
                'robot_description': robot_description
            }],
        ),

        Node(
            package='gazebo_ros',
            executable='spawn_entity.py',
            output='screen',
            arguments=[
                '-entity', LaunchConfiguration('robot_name'),
                '-topic', 'robot_description',
                '-x', LaunchConfiguration('start_x'),
                '-y', LaunchConfiguration('start_y'),
                '-z', LaunchConfiguration('start_z'),
                '-Y', LaunchConfiguration('start_yaw'),
                '-timeout', '1000'
            ],
        ),
    ])
