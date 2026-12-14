# rho_bot

A ROS 2 workspace containing `rho_bot_description`, a simulated four-wheel
differential-drive robot with a 2D lidar and an RGB camera. It is set up for
Gazebo Classic 11 and `slam_toolbox` on ROS 2 Humble.

## What is in the package

```
src/rho_bot_description/
├── CMakeLists.txt
├── package.xml
├── config/
│   └── slam.yaml            # slam_toolbox (online async) parameters
├── launch/
│   ├── launch.simulation.py # start Gazebo, robot_state_publisher, spawn robot
│   └── slam.launch.py       # start slam_toolbox + RViz
├── rviz/
│   └── slam.rviz            # RViz view for mapping
├── urdf/
│   └── rho_bot.urdf         # xacro-based robot description
└── worlds/
    └── new_world.world      # 10 x 10 m room with walls and obstacles
```

The robot description defines:

- `base_footprint` → `base_link` → four continuous wheel joints
- `top_platform_link` with a lidar mast (`lidar_link`) and a camera
  (`camera_link` → `camera_optical_frame`)
- a `gazebo_ros_diff_drive` plugin driving the front wheel pair
- a `gazebo_ros_ray_sensor` lidar publishing `/scan`
- a `gazebo_ros_camera` publishing to `/camera/rho_camera/...`

## Requirements

- ROS 2 Humble
- Gazebo Classic 11 (`gazebo_ros`, `gazebo_plugins`)
- `slam_toolbox`
- `rviz2`
- `xacro`, `robot_state_publisher`

Install the missing pieces on Ubuntu 22.04 with:

```bash
sudo apt install ros-humble-gazebo-ros-pkgs ros-humble-slam-toolbox \
                 ros-humble-rviz2 ros-humble-xacro \
                 ros-humble-robot-state-publisher
```

## Build

```bash
cd ~/rho_bot
source /opt/ros/humble/setup.bash
colcon build --symlink-install
source install/setup.bash
```

## Run the simulation

```bash
source /opt/ros/humble/setup.bash
source install/setup.bash
ros2 launch rho_bot_description launch.simulation.py
```

The robot spawns at the origin and settles on the ground plane. Drive it
with any node that publishes `geometry_msgs/msg/Twist` on `/cmd_vel`, for
example:

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

## Run SLAM

With the simulation running, open a second terminal:

```bash
source /opt/ros/humble/setup.bash
source install/setup.bash
ros2 launch rho_bot_description slam.launch.py
```

This starts `slam_toolbox` (online asynchronous) with
`config/slam.yaml` and opens the mapping view in RViz. Drive the robot
around the world to build the map, then save it from the
`slam_toolbox` panel:

```bash
ros2 service call /slam_toolbox/save_map slam_toolbox/srv/SaveMap \
  "{name: {data: 'rho_map'}}"
```

## Topics and frames

| Topic | Type | Description |
| --- | --- | --- |
| `/cmd_vel` | `geometry_msgs/msg/Twist` | Velocity command |
| `/odom` | `nav_msgs/msg/Odometry` | Wheel odometry |
| `/scan` | `sensor_msgs/msg/LaserScan` | 2D lidar (720 samples, 0.12–15 m) |
| `/joint_states` | `sensor_msgs/msg/JointState` | Wheel joint states |
| `/camera/rho_camera/image_raw` | `sensor_msgs/msg/Image` | RGB camera |
| `/camera/rho_camera/camera_info` | `sensor_msgs/msg/CameraInfo` | Camera calibration |
| `/clock` | `rosgraph_msgs/msg/Clock` | Simulation time |

TF tree: `map` → `odom` → `base_footprint` → `base_link` → sensors/wheels.
`slam_toolbox` publishes the `map` → `odom` transform; the diff-drive plugin
publishes `odom` → `base_footprint`.

## Troubleshooting

- **`Unable to start server[bind: Address already in use]`** – a Gazebo
  server is already running. Stop it with `pkill -f gzserver` before
  launching again.
- **No camera images** – Gazebo needs a display to render camera sensors.
  Run the simulation with a GUI session, or use a virtual display
  (`xvfb-run -s "-screen 0 1280x1024x24" ...`).
- **RViz shows `Fixed Frame: map` errors before SLAM starts** – the `map`
  frame only exists once `slam.launch.py` is running.
- **`xacro` returns an error** – make sure the workspace is sourced and the
  `xacro` package is installed.

## License

Apache-2.0. See [LICENSE](LICENSE).
