"""Run the workspace's acceptance checks on an isolated local ROS domain."""

import argparse
from contextlib import contextmanager
from itertools import count
from math import hypot
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic

from action_msgs.msg import GoalStatus
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from patrol_interfaces.action import GoToWaypoint
from rcl_interfaces.msg import Parameter, ParameterType, ParameterValue
from rcl_interfaces.srv import SetParameters
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, qos_profile_sensor_data
from sensor_msgs.msg import Range
from std_msgs.msg import String
from std_srvs.srv import Trigger
from tf2_ros import Buffer, TransformListener

ROOT = Path(__file__).resolve().parents[1]
WAYPOINTS = [(2.5, 0.5), (2.5, 2.5), (0.5, 2.5), (0.5, 0.5)]
MONITOR_IDS = count(1)


def log_text(path):
    if path.exists():
        return path.read_text(encoding='utf-8', errors='replace')
    return ''


@contextmanager
def process(command, log):
    with log.open('w', encoding='utf-8') as output:
        child = subprocess.Popen(
            command, cwd=ROOT, stdout=output, stderr=subprocess.STDOUT,
            start_new_session=True,
        )
        try:
            yield child
        except Exception:
            print(f'\n{log.name}\n{log_text(log)[-4000:]}', file=sys.stderr)
            raise
        finally:
            if child.poll() is None:
                child.send_signal(signal.SIGINT)
                try:
                    child.wait(timeout=8)
                except subprocess.TimeoutExpired:
                    os.killpg(child.pid, signal.SIGTERM)
                    try:
                        child.wait(timeout=3)
                    except subprocess.TimeoutExpired:
                        os.killpg(child.pid, signal.SIGKILL)
                        child.wait()


def launch(log, *args, route=False):
    return process([
        'ros2', 'launch', 'patrol_lab', 'patrol.launch.py',
        f'autostart_route:={str(route).lower()}', 'dashboard:=false', *args,
    ], log)


class Monitor(Node):
    def __init__(self):
        super().__init__(f'check_monitor_{next(MONITOR_IDS)}', namespace='/patrol')
        self.ranges = 0
        self.position = None
        self.velocity = None
        self.command = None
        self.status = None

        latched = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.create_subscription(Range, 'range', self.on_range, qos_profile_sensor_data)
        self.create_subscription(Odometry, 'odom', self.on_odom, 10)
        self.create_subscription(Twist, 'cmd_vel', self.on_command, 10)
        self.create_subscription(String, 'status', self.on_status, latched)
        self.action = ActionClient(self, GoToWaypoint, 'go_to_waypoint')
        self.parameters = self.create_client(SetParameters, 'simulator/set_parameters')
        self.reset = self.create_client(Trigger, 'reset')
        self.tf_buffer = Buffer()
        self.tf_listener = TransformListener(self.tf_buffer, self)

    def on_range(self, _message):
        self.ranges += 1

    def on_odom(self, message):
        pose = message.pose.pose.position
        self.position = (pose.x, pose.y)
        twist = message.twist.twist
        self.velocity = (twist.linear.x, twist.angular.z)

    def on_command(self, message):
        self.command = (message.linear.x, message.angular.z)

    def on_status(self, message):
        self.status = message.data

    def until(self, condition, label, seconds=8.0):
        stop_at = monotonic() + seconds
        while not condition():
            if monotonic() >= stop_at:
                raise AssertionError(
                    f'{label}: status={self.status}, position={self.position}, '
                    f'command={self.command}, odom velocity={self.velocity}, range count={self.ranges}'
                )
            rclpy.spin_once(self, timeout_sec=0.05)

    def resolve(self, future, label):
        self.until(future.done, label)
        return future.result()

    def ready(self):
        self.until(
            lambda: self.status == 'ready' and self.action.server_is_ready()
            and self.ranges >= 3 and self.position is not None,
            'controller, simulator, and sensor are ready',
        )

    def goal(self, x=2.5, y=0.5):
        return self.resolve(self.action.send_goal_async(GoToWaypoint.Goal(x=x, y=y)), 'goal response')

    def finish_goal(self, handle, status, reason):
        result = self.resolve(handle.get_result_async(), f'goal result: {reason}')
        assert result.status == status, result
        assert result.result.reason == reason, result
        self.until(lambda: self.status == reason and self.command == (0.0, 0.0), 'zero command')

    def disable_feedback(self, parameter):
        self.until(self.parameters.service_is_ready, 'parameter service')
        request = SetParameters.Request(parameters=[
            Parameter(
                name=parameter,
                value=ParameterValue(type=ParameterType.PARAMETER_BOOL, bool_value=False),
            ),
        ])
        response = self.resolve(self.parameters.call_async(request), 'parameter changed')
        assert response.results[0].successful, response


@contextmanager
def monitoring():
    monitor = Monitor()
    try:
        yield monitor
    finally:
        monitor.destroy_node()


def test_route(directory):
    log = directory / 'route.log'
    with launch(log, route=True), monitoring() as monitor:
        monitor.until(lambda: 'Route complete.' in log_text(log), '3 waypoints and home', 75.0)
        for index, (x, y) in enumerate(WAYPOINTS, start=1):
            assert f'Waypoint {index}/4: ({x:.2f}, {y:.2f})' in log_text(log)
            assert f'Waypoint {index} reached.' in log_text(log)
        monitor.until(
            lambda: monitor.position and hypot(monitor.position[0] - 0.5, monitor.position[1] - 0.5) <= 0.11,
            'home position',
        )
        mount = monitor.tf_buffer.lookup_transform('base_link', 'range_link', rclpy.time.Time())
        assert abs(mount.transform.translation.x - 0.10) < 0.001
        monitor.until(monitor.reset.service_is_ready, 'reset service')
        reset_response = monitor.resolve(monitor.reset.call_async(Trigger.Request()), 'reset request')
        assert reset_response.success
        monitor.until(lambda: monitor.position == (0.5, 0.5), 'reset position')
    print('PASS 3地点巡回・帰還・座標変換・リセット', flush=True)


def drive_into_obstacle(monitor):
    handle = monitor.goal()
    assert handle.accepted
    monitor.until(lambda: monitor.status == 'moving', 'robot started moving')
    monitor.finish_goal(handle, GoalStatus.STATUS_ABORTED, 'obstacle')
    monitor.until(lambda: monitor.velocity == (0.0, 0.0), 'simulator stopped')
    return monitor.position[0]


def test_obstacle(directory):
    bag = directory / 'obstacle_run'
    log = directory / 'obstacle-default.log'
    with launch(log, 'obstacle:=true'), monitoring() as monitor:
        monitor.ready()
        bag_log = directory / 'record.log'
        with process([
            'ros2', 'bag', 'record', '--storage', 'mcap', '--output', str(bag),
            '--topics', '/patrol/range', '/patrol/cmd_vel', '/patrol/odom',
        ], bag_log):
            monitor.until(
                lambda: all('Subscribed to topic ' in log_text(bag_log)
                            and topic in log_text(bag_log)
                            for topic in ('/patrol/range', '/patrol/cmd_vel', '/patrol/odom')),
                'rosbag subscribed to the three topics',
            )
            default_stop = drive_into_obstacle(monitor)
    assert 0.97 <= default_stop <= 1.12, default_stop

    parameters = directory / 'farther-stop.yaml'
    parameters.write_text('/patrol/controller:\n  ros__parameters:\n    stop_distance: 0.50\n')
    with launch(directory / 'obstacle-farther.log', 'obstacle:=true', f'params_file:={parameters}'), monitoring() as monitor:
        monitor.ready()
        farther_stop = drive_into_obstacle(monitor)

    assert 0.13 <= default_stop - farther_stop <= 0.27, (default_stop, farther_stop)
    print(f'PASS 障害物で停止・停止距離の変更 ({default_stop:.2f} m → {farther_stop:.2f} m)', flush=True)
    return bag


def test_bag(directory, bag):
    report = subprocess.check_output(['ros2', 'bag', 'info', str(bag)], text=True, timeout=10)
    assert 'mcap' in report.lower()
    for topic in ('/patrol/range', '/patrol/cmd_vel', '/patrol/odom'):
        assert topic in report
    with monitoring() as monitor, process([
        'ros2', 'bag', 'play', str(bag), '--delay', '0.5',
    ], directory / 'play.log'):
        monitor.until(
            lambda: monitor.ranges >= 5 and monitor.position is not None and monitor.command is not None,
            'recorded messages replayed',
            12.0,
        )
    print('PASS rosbag MCAPの記録・再生', flush=True)


def test_interruption(directory, label, parameter, status, reason):
    with launch(directory / f'{label}.log'), monitoring() as monitor:
        monitor.ready()
        assert not monitor.goal(x=-1.0).accepted
        handle = monitor.goal()
        assert handle.accepted
        monitor.until(lambda: monitor.status == 'moving', 'robot started moving')
        assert not monitor.goal(x=2.0).accepted
        if parameter is None:
            response = monitor.resolve(handle.cancel_goal_async(), 'cancel response')
            assert response.goals_canceling
        else:
            monitor.disable_feedback(parameter)
        monitor.until(lambda: monitor.status == reason and monitor.command == (0.0, 0.0), label, 1.25)
        monitor.finish_goal(handle, status, reason)
    print(f'PASS {label}', flush=True)


def test_command_timeout(directory):
    with process(
        ['ros2', 'run', 'patrol_lab', 'simulator'], directory / 'command-timeout.log',
    ), monitoring() as monitor:
        publisher = monitor.create_publisher(Twist, 'cmd_vel', 10)
        monitor.until(
            lambda: publisher.get_subscription_count() > 0 and monitor.position is not None,
            'simulator ready for isolated velocity test',
        )
        command = Twist()
        command.linear.x = 0.25
        publisher.publish(command)
        monitor.until(lambda: monitor.velocity == (0.25, 0.0), 'simulator received velocity')
        monitor.until(lambda: monitor.velocity == (0.0, 0.0), 'old velocity expired', 1.25)
    print('PASS 速度指示の途絶', flush=True)


def test_csv(directory):
    log = directory / 'csv.log'
    with launch(log, f'csv_path:={ROOT / "data" / "clear_distance.csv"}', route=True), monitoring() as monitor:
        monitor.until(lambda: monitor.status == 'moving', 'robot follows recorded data')
        monitor.until(
            lambda: monitor.status == 'sensor_timeout' and monitor.command == (0.0, 0.0),
            'robot stops after the last CSV row',
            8.0,
        )
        assert 'End of CSV' in log_text(log)
    print('PASS 距離CSVの再生・記録の終了による停止', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--save-bag', type=Path, help='save the obstacle recording to a new directory')
    options = parser.parse_args()
    if options.save_bag and options.save_bag.exists():
        parser.error(f'{options.save_bag} already exists')

    assert os.environ.get('ROS_DISTRO') == 'jazzy', 'The Jazzy environment was not loaded.'
    subprocess.run([sys.executable, '-m', 'pytest', '-q', 'tests'], cwd=ROOT, check=True)

    # Lessons use 42. The check uses a separate local domain to avoid moving that robot.
    os.environ['ROS_DOMAIN_ID'] = '73'
    with TemporaryDirectory(prefix='patrol-check-') as location:
        directory = Path(location)
        rclpy.init()
        try:
            test_route(directory)
            bag = test_obstacle(directory)
            test_bag(directory, bag)
            test_interruption(
                directory, '距離データの途絶', 'range_enabled',
                GoalStatus.STATUS_ABORTED, 'sensor_timeout',
            )
            test_interruption(
                directory, '位置データの途絶', 'odom_enabled',
                GoalStatus.STATUS_ABORTED, 'odom_timeout',
            )
            test_interruption(directory, 'Actionのキャンセル', None, GoalStatus.STATUS_CANCELED, 'canceled')
            test_command_timeout(directory)
            test_csv(directory)
            if options.save_bag:
                shutil.copytree(bag, options.save_bag)
        finally:
            rclpy.try_shutdown()

    print('すべての確認に合格しました。', flush=True)


if __name__ == '__main__':
    main()
