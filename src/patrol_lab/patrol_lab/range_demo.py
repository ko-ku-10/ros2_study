"""The small publisher/subscriber example used in Chapter 2."""

from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Range

from .node_helpers import run_node


class RangeTalker(Node):
    def __init__(self):
        super().__init__('range_talker', namespace='/practice')
        self.publisher = self.create_publisher(Range, 'range', qos_profile_sensor_data)
        self.create_timer(1.0, self.send_distance)

    def send_distance(self):
        message = Range()
        message.header.stamp = self.get_clock().now().to_msg()
        message.header.frame_id = 'range_link'
        message.radiation_type = Range.INFRARED
        message.min_range = 0.02
        message.max_range = 4.0
        message.range = 0.75
        self.publisher.publish(message)
        self.get_logger().info(f'Sent {message.range:.2f} m')


class RangeListener(Node):
    def __init__(self):
        super().__init__('range_listener', namespace='/practice')
        self.create_subscription(Range, 'range', self.on_distance, qos_profile_sensor_data)

    def on_distance(self, message):
        self.get_logger().info(f'Received {message.range:.2f} m')


def talker_main(args=None):
    run_node(RangeTalker, args)


def listener_main(args=None):
    run_node(RangeListener, args)
