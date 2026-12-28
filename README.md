# TM-EPOCH-06

A ROS 2-based robotic arm project using the Unitree D1-550 model. The project focuses on simulation, joint control, perception and motion planning.

## Installation

```bash
git clone https://github.com/NAVANEETY/TM-EPOCH-06.git
cd TM-EPOCH-06

colcon build --symlink-install
source install/setup.bash
```

## Run Gazebo Simulation

```bash
ros2 launch tm_epoch_simulation spawn_tm_epoch.launch.py
```

## Run RViz

```bash
ros2 launch tm_epoch_description display.launch.py
```
Use the Joint State Publisher GUI to move the robot joints in RViz.

## Move the Joints from Terminal

```bash
ros2 action send_goal /joint_trajectory_controller/follow_joint_trajectory control_msgs/action/FollowJointTrajectory "{trajectory: {joint_names: ['Joint3'], points: [{positions: [0.0], time_from_start: {sec: 3}}]}}"
```
## Run Joint Control GUI 
```bash
python3 src/tm_epoch_control/tm_epoch_control/joint_gui.py
```
Run gazebo world using the launch file and in new terminal, run the above command to open GUI
## Project Structure

```text
src/
├── tm_epoch_bringup/
├── tm_epoch_control/
├── tm_epoch_dashboard/
├── tm_epoch_description/
├── tm_epoch_motion_planning/
├── tm_epoch_perception/
├── tm_epoch_simulation/
└── tm_epoch_task_planning/
```

## Status

Under active development.
