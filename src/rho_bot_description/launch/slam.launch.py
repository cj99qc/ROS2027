import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource

from launch_ros.actions import Node


def generate_launch_description():

    package_name = "rho_bot_description"

    package_share = get_package_share_directory(package_name)

    slam_config = os.path.join(
        package_share,
        "config",
        "slam.yaml"
    )

    rviz_config = os.path.join(
        package_share,
        "rviz",
        "slam.rviz"
    )

    slam_toolbox_launch = os.path.join(
        get_package_share_directory("slam_toolbox"),
        "launch",
        "online_async_launch.py"
    )

    slam = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(slam_toolbox_launch),
        launch_arguments={
            "slam_params_file": slam_config,
            "use_sim_time": "true"
        }.items()
    )

    rviz = Node(
        package="rviz2",
        executable="rviz2",
        name="rviz2",
        output="screen",
        arguments=[
            "-d",
            rviz_config
        ],
        parameters=[
            {
                "use_sim_time": True
            }
        ]
    )

    return LaunchDescription([
        slam,
        rviz
    ])