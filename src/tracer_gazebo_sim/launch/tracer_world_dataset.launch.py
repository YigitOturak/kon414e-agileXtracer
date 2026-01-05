import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    IncludeLaunchDescription,
    ExecuteProcess,
    SetEnvironmentVariable,
    DeclareLaunchArgument,
)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    tracer_gazebo_sim_share = get_package_share_directory('tracer_gazebo_sim')
    gazebo_ros_share = get_package_share_directory('gazebo_ros')

    # Launch arg: use_sim_time
    use_sim_time_arg = DeclareLaunchArgument(
        'use_sim_time',
        default_value='true'
    )
    use_sim_time = LaunchConfiguration('use_sim_time')

    # World
    factory_world_path = '/home/yigit/tracer_ws/last_world.model'

    factory_models_path = (
        '/home/yigit/tracer_ws/src/tracer_gazebo_sim/worlds/'
        'Dataset-of-Gazebo-Worlds-Models-and-Maps/worlds/factory/models'
    )

    existing_model_path = os.environ.get('GAZEBO_MODEL_PATH', '')
    new_model_path = factory_models_path + (':' + existing_model_path if existing_model_path else '')

    set_gazebo_model_path = SetEnvironmentVariable(
        name='GAZEBO_MODEL_PATH',
        value=new_model_path
    )

    gazebo_simulator = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(gazebo_ros_share, 'launch', 'gazebo.launch.py')
        ),
        launch_arguments={
            'world': factory_world_path,
            'verbose': 'true',
        }.items()
    )

    car_sim_options = {
        'start_x': '-6.87',
        'start_y': '4.56',
        'start_z': '0.5',
        'start_yaw': '0',
        'pub_tf': 'true',
        'tf_freq': '100.0',
        'blue': 'false',
        # tracer_spawn.launch.py zaten robot_state_publisher'a use_sim_time veriyor,
        # ama ileride LaunchConfiguration’a geçirmek istersen buraya arg ekleyebilirsin:
        # 'use_sim_time': use_sim_time,
    }

    spawn_tracer = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(tracer_gazebo_sim_share, 'launch', 'tracer_spawn.launch.py')
        ),
        launch_arguments=car_sim_options.items()
    )

    cmd_vel_pub = ExecuteProcess(
        cmd=[
            'python3',
            '/home/yigit/tracer_ws/src/tracer_cmd_vel/tracer_cmd_vel/cmd_vel_pub.py'
        ],
        output='screen'
    )

    rviz2 = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        parameters=[{'use_sim_time': use_sim_time}],
    )

    return LaunchDescription([
        use_sim_time_arg,
        set_gazebo_model_path,
        gazebo_simulator,
        spawn_tracer,
        cmd_vel_pub,
        rviz2,
    ])
