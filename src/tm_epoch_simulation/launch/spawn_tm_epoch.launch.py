import os
from launch.actions import SetEnvironmentVariable
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, PathJoinSubstitution, FindExecutable

from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():

    # Robot description
    robot_description_file = PathJoinSubstitution([
        FindPackageShare('tm_epoch_description'),
        'urdf',
        'tm_epoch.urdf.xacro'
    ])

    robot_description = Command([
        FindExecutable(name='xacro'),
        ' ',
        robot_description_file
    ])

    # Robot State Publisher
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': robot_description,
            'use_sim_time': True
        }]
    )

    # Gazebo world
    world_file = PathJoinSubstitution([
        FindPackageShare('tm_epoch_simulation'),
        'worlds',
        'tm_epoch_world.sdf'
    ])

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                '/opt/ros/jazzy/share/ros_gz_sim/launch',
                'gz_sim.launch.py'
            )
        ),
        launch_arguments={
            'gz_args': ['-r ', world_file]
        }.items()
    )

    # Spawning robotic arm in Gazebo
    spawn_robot = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-topic', 'robot_description',
            '-name', 'tm_epoch',
            '-z', '0.0'
        ],
        output='screen'
    )
    description_share = os.path.join(
    os.path.expanduser('~'),
    'TM-EPOCH-06',
    'install',
    'tm_epoch_description',
    'share'
    )

    gazebo_resource_path = SetEnvironmentVariable(
        name='GZ_SIM_RESOURCE_PATH',
        value=[
            description_share,
            ':',
            os.environ.get('GZ_SIM_RESOURCE_PATH', '')
        ]
    )
    camera_bridge = Node(
    package='ros_gz_image',
    executable='image_bridge',
    arguments=['/tm_epoch/camera/image'],
    output='screen'
    )  
    joint_state_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['joint_state_broadcaster'],
        output='screen'
    )
    trajectory_controller_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['joint_trajectory_controller'],
        output='screen'
    )
    gripper_controller_spawner = Node(
        package='controller_manager',
        executable='spawner',
        arguments=['gripper_controller'],
        output='screen'
    )
    return LaunchDescription([
        gazebo_resource_path,
        gazebo,
        robot_state_publisher,
        TimerAction(
            period=5.0,
            actions=[spawn_robot,joint_state_spawner,trajectory_controller_spawner,gripper_controller_spawner]
        ),
        camera_bridge
    ])
