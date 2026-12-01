"""Convert a waypoint into velocity commands and stop on stale feedback."""

from math import hypot, isfinite
from time import monotonic

from geometry_msgs.msg import PointStamped, Twist
from nav_msgs.msg import Odometry
from patrol_interfaces.action import GoToWaypoint
from rcl_interfaces.msg import SetParametersResult
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, qos_profile_sensor_data
from rclpy.task import Future
from sensor_msgs.msg import Range
from std_msgs.msg import String

from .model import (
    DATA_TIMEOUT_SECONDS, MAX_RANGE_M, MIN_RANGE_M, TICK_SECONDS, Pose,
    inside_room, motion_toward, valid_range,
)
from .node_helpers import read_heading, run_node

STOP_DISTANCE_M = 0.30  # 第1章では 0.50 に変えて、停止位置を比べる。
GOAL_TIMEOUT_SECONDS = 30.0


class Controller(Node):
    def __init__(self):
        super().__init__('controller', namespace='/patrol')
        self.declare_parameter('stop_distance', STOP_DISTANCE_M)
        self.declare_parameter('speed', 0.25)
        self.declare_parameter('turn_speed', 0.8)
        initial_parameters = [
            self.get_parameter(name) for name in ('stop_distance', 'speed', 'turn_speed')
        ]
        if not self.validate_parameters(initial_parameters).successful:
            raise ValueError('Invalid initial stop_distance, speed, or turn_speed.')
        self.add_on_set_parameters_callback(self.validate_parameters)

        self.pose = Pose()
        self.range_m = float('inf')
        self.range_received_at = float('-inf')
        self.odom_received_at = float('-inf')
        self.goal_reserved = False
        self.goal_handle = None
        self.goal_finished = None
        self.goal_started_at = 0.0
        self.status = None

        latched = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.velocity_pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.status_pub = self.create_publisher(String, 'status', latched)
        self.target_pub = self.create_publisher(PointStamped, 'target', latched)
        self.create_subscription(Odometry, 'odom', self.on_odom, 10)
        self.create_subscription(Range, 'range', self.on_range, qos_profile_sensor_data)
        self.action = ActionServer(
            self, GoToWaypoint, 'go_to_waypoint',
            execute_callback=self.execute,
            goal_callback=self.accept_goal,
            cancel_callback=self.allow_cancel,
            callback_group=ReentrantCallbackGroup(),
        )
        self.create_timer(TICK_SECONDS, self.control_step)
        self.set_status('ready')

    def validate_parameters(self, parameters):
        bounds = {
            'stop_distance': (MIN_RANGE_M, MAX_RANGE_M),
            'speed': (0.05, 0.5),
            'turn_speed': (0.1, 1.6),
        }
        for parameter in parameters:
            if parameter.name in bounds:
                minimum, maximum = bounds[parameter.name]
                if not isinstance(parameter.value, float) or not minimum <= parameter.value <= maximum:
                    return SetParametersResult(
                        successful=False,
                        reason=f'{parameter.name} must be a float between {minimum} and {maximum}',
                    )
        return SetParametersResult(successful=True)

    def on_odom(self, message):
        pose = message.pose.pose
        heading = read_heading(pose.orientation)
        if all(isfinite(value) for value in (pose.position.x, pose.position.y, heading)):
            self.pose = Pose(pose.position.x, pose.position.y, heading)
            self.odom_received_at = monotonic()

    def on_range(self, message):
        if valid_range(message.range, message.min_range, message.max_range):
            self.range_m = message.range
            self.range_received_at = monotonic()

    def accept_goal(self, request):
        if self.goal_reserved or not inside_room(request.x, request.y):
            return GoalResponse.REJECT
        self.goal_reserved = True
        return GoalResponse.ACCEPT

    def allow_cancel(self, goal_handle):
        if self.goal_handle is goal_handle and self.goal_finished.done():
            return CancelResponse.REJECT
        return CancelResponse.ACCEPT

    async def execute(self, goal_handle):
        self.goal_handle = goal_handle
        self.goal_started_at = monotonic()
        self.goal_finished = Future(executor=self.executor)

        target = PointStamped()
        target.header.stamp = self.get_clock().now().to_msg()
        target.header.frame_id = 'odom'
        target.point.x = goal_handle.request.x
        target.point.y = goal_handle.request.y
        self.target_pub.publish(target)
        self.set_status('starting')

        reason = await self.goal_finished
        if reason == 'reached':
            goal_handle.succeed()
        elif reason == 'canceled':
            goal_handle.canceled()
        else:
            goal_handle.abort()
        self.goal_handle = None
        self.goal_reserved = False
        return GoToWaypoint.Result(reason=reason)

    def control_step(self):
        goal = self.goal_handle
        if goal is None or self.goal_finished.done():
            self.publish_velocity()
            return

        now = monotonic()
        if goal.is_cancel_requested:
            self.finish('canceled')
        elif now - self.range_received_at >= DATA_TIMEOUT_SECONDS:
            self.finish('sensor_timeout')
        elif now - self.odom_received_at >= DATA_TIMEOUT_SECONDS:
            self.finish('odom_timeout')
        elif self.range_m <= self.get_parameter('stop_distance').value:
            self.finish('obstacle')
        elif now - self.goal_started_at >= GOAL_TIMEOUT_SECONDS:
            self.finish('goal_timeout')
        else:
            linear, angular, remaining = motion_toward(
                self.pose, goal.request.x, goal.request.y,
                self.get_parameter('speed').value, self.get_parameter('turn_speed').value,
            )
            goal.publish_feedback(GoToWaypoint.Feedback(remaining_distance_m=remaining))
            if linear == 0.0 and angular == 0.0:
                self.finish('reached')
            else:
                self.set_status('turning' if angular else 'moving')
                self.publish_velocity(linear, angular)

    def publish_velocity(self, linear=0.0, angular=0.0):
        command = Twist()
        command.linear.x = linear
        command.angular.z = angular
        self.velocity_pub.publish(command)

    def finish(self, reason):
        self.publish_velocity()
        self.set_status(reason)
        self.goal_finished.set_result(reason)

    def set_status(self, status):
        if self.status != status:
            self.status = status
            self.status_pub.publish(String(data=status))


def main(args=None):
    run_node(Controller, args)
