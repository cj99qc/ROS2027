import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command

from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():

    package_name = "rho_bot_description"

    package_share = get_package_share_directory(package_name)

    urdf_file = os.path.join(
        package_share,
        "urdf",
        "rho_bot.urdf"
    )

    world_file = os.path.join(
        package_share,
        "worlds",
        "new_world.world"
    )

    gazebo_launch_file = os.path.join(
        get_package_share_directory("gazebo_ros"),
        "launch",
        "gazebo.launch.py"
    )

    robot_description = ParameterValue(
        Command(["xacro ", urdf_file]),
        value_type=str
    )

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(gazebo_launch_file),
        launch_arguments={
            "world": world_file,
            "verbose": "true"
        }.items()
    )

    robot_state_publisher = Node(
        package="robot_state_publisher",
        executable="robot_state_publisher",
        name="robot_state_publisher",
        output="screen",
        parameters=[
            {
                "robot_description": robot_description,
                "use_sim_time": True
            }
        ]
    )

    spawn_robot = Node(
        package="gazebo_ros",
        executable="spawn_entity.py",
        name="spawn_rho_bot",
        output="screen",
        arguments=[
            "-topic",
            "robot_description",
            "-entity",
            "rho_bot",
            "-x",
            "0.0",
            "-y",
            "0.0",
            "-z",
            "0.05"
        ]
    )

    return LaunchDescription([
        gazebo,
        robot_state_publisher,
        spawn_robot
    ])