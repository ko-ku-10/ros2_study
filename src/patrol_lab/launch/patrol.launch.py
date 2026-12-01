from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, OpaqueFunction
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def make_nodes(context, share_dir):
    csv_path = LaunchConfiguration('csv_path').perform(context)
    obstacle = ParameterValue(LaunchConfiguration('obstacle'), value_type=bool)
    params_file = LaunchConfiguration('params_file')
    nodes = [
        Node(
            package='patrol_lab', executable='simulator',
            parameters=[{'obstacle': obstacle, 'range_enabled': not csv_path}],
            output='screen',
        ),
        Node(
            package='robot_state_publisher', executable='robot_state_publisher',
            parameters=[{'robot_description': (share_dir / 'urdf' / 'patrol.urdf').read_text()}],
            output='screen',
        ),
        Node(
            package='patrol_lab', executable='controller',
            parameters=[params_file], output='screen',
        ),
        Node(
            package='patrol_lab', executable='route',
            parameters=[params_file], output='screen',
            condition=IfCondition(LaunchConfiguration('autostart_route')),
        ),
        Node(
            package='patrol_lab', executable='dashboard',
            parameters=[{'obstacle': obstacle}], output='screen',
            condition=IfCondition(LaunchConfiguration('dashboard')),
        ),
    ]
    if csv_path:
        nodes.append(Node(
            package='patrol_lab', executable='distance_csv',
            parameters=[{'csv_path': csv_path}], output='screen',
        ))
    return nodes


def generate_launch_description():
    share_dir = Path(get_package_share_directory('patrol_lab'))
    return LaunchDescription([
        DeclareLaunchArgument('obstacle', default_value='false'),
        DeclareLaunchArgument('autostart_route', default_value='true'),
        DeclareLaunchArgument('dashboard', default_value='true'),
        DeclareLaunchArgument('csv_path', default_value=''),
        DeclareLaunchArgument(
            'params_file', default_value=str(share_dir / 'config' / 'patrol.yaml'),
        ),
        OpaqueFunction(function=make_nodes, args=[share_dir]),
    ])
