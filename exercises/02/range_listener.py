"""Subscribe to the distance topic and print each reading."""

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Range


class RangeListener(Node):
    def __init__(self):
        super().__init__('range_listener', namespace='/practice')
        # TODO 1: Subscribe to 'range' using the same type and QoS as the publisher.

    def on_distance(self, message):
        # TODO 2: Print message.range in a ROS log.
        raise NotImplementedError('Fill TODO 2 in on_distance')


def main():
    rclpy.init()
    node = RangeListener()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
