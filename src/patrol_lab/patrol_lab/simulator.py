"""A small 2D robot that consumes velocity commands and publishes feedback."""

from math import cos, isfinite, sin
from time import monotonic

from geometry_msgs.msg import TransformStamped, Twist
from nav_msgs.msg import Odometry
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Range
from std_srvs.srv import Trigger
from tf2_ros import TransformBroadcaster

from .model import (
    DATA_TIMEOUT_SECONDS, MAX_RANGE_M, MIN_RANGE_M, Pose, TICK_SECONDS,
    in_obstacle, inside_room, range_ahead, wrap_angle,
)
from .node_helpers import run_node, set_heading


class Simulator(Node):
    def __init__(self):
        super().__init__('simulator', namespace='/patrol')
        self.declare_parameter('obstacle', False)
        self.declare_parameter('range_enabled', True)
        self.declare_parameter('odom_enabled', True)
        self.pose = Pose()
        self.last_command = Twist()
        self.command_received_at = float('-inf')
        self.last_tick = monotonic()

        self.range_pub = self.create_publisher(Range, 'range', qos_profile_sensor_data)
        self.odom_pub = self.create_publisher(Odometry, 'odom', 10)
        self.tf = TransformBroadcaster(self)
        self.create_subscription(Twist, 'cmd_vel', self.receive_command, 10)
        self.create_service(Trigger, 'reset', self.reset)
        self.create_timer(TICK_SECONDS, self.step)

    def receive_command(self, command):
        if isfinite(command.linear.x) and isfinite(command.angular.z):
            self.last_command = command
            self.command_received_at = monotonic()

    def commanded_velocity(self, now):
        if now - self.command_received_at >= DATA_TIMEOUT_SECONDS:
            return 0.0, 0.0
        return self.last_command.linear.x, self.last_command.angular.z

    def reset(self, _request, response):
        if self.commanded_velocity(monotonic()) != (0.0, 0.0):
            response.message = 'Stop the route before resetting.'
            return response
        self.pose = Pose()
        response.success = True
        response.message = 'Reset to (0.5, 0.5), facing +x.'
        return response

    def step(self):
        now = monotonic()
        elapsed = min(now - self.last_tick, TICK_SECONDS)
        self.last_tick = now
        linear, angular = self.commanded_velocity(now)
        obstacle = self.get_parameter('obstacle').value

        x = self.pose.x + elapsed * linear * cos(self.pose.yaw)
        y = self.pose.y + elapsed * linear * sin(self.pose.yaw)
        if inside_room(x, y) and not (obstacle and in_obstacle(x, y)):
            self.pose.x, self.pose.y = x, y
        else:
            linear = 0.0
        self.pose.yaw = wrap_angle(self.pose.yaw + elapsed * angular)

        stamp = self.get_clock().now().to_msg()
        if self.get_parameter('odom_enabled').value:
            self.publish_odometry(stamp, linear, angular)
        if self.get_parameter('range_enabled').value:
            self.publish_range(stamp, obstacle)

    def publish_odometry(self, stamp, linear, angular):
        odom = Odometry()
        odom.header.stamp = stamp
        odom.header.frame_id = 'odom'
        odom.child_frame_id = 'base_link'
        odom.pose.pose.position.x = self.pose.x
        odom.pose.pose.position.y = self.pose.y
        set_heading(odom.pose.pose.orientation, self.pose.yaw)
        odom.twist.twist.linear.x = linear
        odom.twist.twist.angular.z = angular
        self.odom_pub.publish(odom)

        transform = TransformStamped()
        transform.header = odom.header
        transform.child_frame_id = odom.child_frame_id
        transform.transform.translation.x = self.pose.x
        transform.transform.translation.y = self.pose.y
        transform.transform.rotation = odom.pose.pose.orientation
        self.tf.sendTransform(transform)

    def publish_range(self, stamp, obstacle):
        reading = Range()
        reading.header.stamp = stamp
        reading.header.frame_id = 'range_link'
        reading.radiation_type = Range.INFRARED
        reading.field_of_view = 0.0
        reading.min_range = MIN_RANGE_M
        reading.max_range = MAX_RANGE_M
        reading.range = range_ahead(self.pose, obstacle)
        self.range_pub.publish(reading)


def main(args=None):
    run_node(Simulator, args)
