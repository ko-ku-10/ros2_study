"""An action client that sends one waypoint at a time."""

from time import monotonic

from action_msgs.msg import GoalStatus
from nav_msgs.msg import Odometry
from patrol_interfaces.action import GoToWaypoint
from rclpy.action import ActionClient
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Range

from .model import inside_room, valid_range
from .node_helpers import run_node

DEFAULT_ROUTE = [2.5, 0.5, 2.5, 2.5, 0.5, 2.5, 0.5, 0.5]


class Route(Node):
    def __init__(self):
        super().__init__('route', namespace='/patrol')
        coordinates = self.declare_parameter('waypoints', DEFAULT_ROUTE).value
        if not coordinates or len(coordinates) % 2:
            raise ValueError('waypoints must be an array of x, y pairs')
        self.points = list(zip(coordinates[::2], coordinates[1::2]))
        if any(not inside_room(x, y) for x, y in self.points):
            raise ValueError('all waypoints must be inside the room')

        self.index = 0
        self.got_range = False
        self.got_odom = False
        self.ready_since = None
        self.started_at = monotonic()
        self.client = ActionClient(self, GoToWaypoint, 'go_to_waypoint')
        self.create_subscription(Range, 'range', self.on_range, qos_profile_sensor_data)
        self.create_subscription(Odometry, 'odom', self.on_odom, 10)
        self.start_timer = self.create_timer(0.1, self.start_when_ready)

    def on_range(self, message):
        if valid_range(message.range, message.min_range, message.max_range):
            self.got_range = True

    def on_odom(self, _message):
        self.got_odom = True

    def start_when_ready(self):
        now = monotonic()
        if self.client.server_is_ready() and self.got_range and self.got_odom:
            if self.ready_since is None:
                self.ready_since = now
            if now - self.ready_since >= 0.2:
                self.start_timer.cancel()
                self.send_next()
        elif now - self.started_at >= 10.0:
            self.start_timer.cancel()
            self.get_logger().error('Route waiting ended: action, range, or odom unavailable.')

    def send_next(self):
        x, y = self.points[self.index]
        self.get_logger().info(f'Waypoint {self.index + 1}/{len(self.points)}: ({x:.2f}, {y:.2f})')
        request = GoToWaypoint.Goal(x=x, y=y)
        self.client.send_goal_async(request).add_done_callback(self.on_goal_response)

    def on_goal_response(self, future):
        handle = future.result()
        if not handle.accepted:
            self.get_logger().error('Route stopped: goal rejected.')
            return
        handle.get_result_async().add_done_callback(self.on_result)

    def on_result(self, future):
        result = future.result()
        if result.status != GoalStatus.STATUS_SUCCEEDED:
            self.get_logger().warn(f'Route stopped: {result.result.reason}')
            return

        self.get_logger().info(f'Waypoint {self.index + 1} reached.')
        self.index += 1
        if self.index == len(self.points):
            self.get_logger().info('Route complete.')
        else:
            self.send_next()


def main(args=None):
    run_node(Route, args)
