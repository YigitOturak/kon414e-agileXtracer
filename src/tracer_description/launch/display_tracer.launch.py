from ament_index_python.packages import get_package_share_path

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

def generate_launch_description():
    pkg_path = get_package_share_path('tracer_description')
    default_model_path = pkg_path / 'urdf/tracer_v1.xacro'
    default_rviz_config_path = pkg_path / 'rviz/rviz.rviz'
    default_extras_path = pkg_path / 'urdf/empty.urdf'

    # --- Launch args (DECLARE BEFORE USE) ---
    gui_arg = DeclareLaunchArgument(
        name='gui', default_value='true', choices=['true', 'false'],
        description='Use joint_state_publisher_gui'
    )
    model_arg = DeclareLaunchArgument(
        name='model', default_value=str(default_model_path),
        description='Absolute path to robot xacro/urdf'
    )
    rviz_arg = DeclareLaunchArgument(
        name='rvizconfig', default_value=str(default_rviz_config_path),
        description='Absolute path to RViz config'
    )
    extras_arg = DeclareLaunchArgument(
        name='urdf_extras', default_value=str(default_extras_path),
        description='URDF/Xacro file to include into tracer_v1.xacro as urdf_extras'
    )

    # --- Robot description via xacro (NOW we can use urdf_extras) ---
    robot_description = ParameterValue(
        Command([
            'xacro ',
            LaunchConfiguration('model'),
            ' urdf_extras:=', LaunchConfiguration('urdf_extras'),
        ]),
        value_type=str
    )

    # --- Nodes (use_sim_time for Gazebo) ---
    joint_state_publisher_node = Node(
        package='joint_state_publisher',
        executable='joint_state_publisher',
        condition=UnlessCondition(LaunchConfiguration('gui')),
        parameters=[{'use_sim_time': True}],
    )

    joint_state_publisher_gui_node = Node(
        package='joint_state_publisher_gui',
        executable='joint_state_publisher_gui',
        condition=IfCondition(LaunchConfiguration('gui')),
        parameters=[{'use_sim_time': True}],
    )

    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_description, 'use_sim_time': True}],
    )

    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', LaunchConfiguration('rvizconfig')],
        parameters=[{'use_sim_time': True}],
    )

    return LaunchDescription([
        gui_arg,
        model_arg,
        rviz_arg,
        #extras_arg,                 # <-- include this
        joint_state_publisher_node,
        joint_state_publisher_gui_node,
        robot_state_publisher_node,
        rviz_node
    ])
