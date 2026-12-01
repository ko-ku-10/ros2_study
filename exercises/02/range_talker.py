"""Fill the three TODOs and send a distance once per second."""

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Range


class RangeTalker(Node):
    def __init__(self):
        super().__init__('range_talker', namespace='/practice')
        # TODO 1: Create a Range publisher on the relative topic 'range'.
        self.publisher = None
        self.create_timer(1.0, self.send_distance)

    def send_distance(self):
        message = Range()
        message.header.stamp = self.get_clock().now().to_msg()
        message.header.frame_id = 'range_link'
        message.radiation_type = Range.INFRARED
        message.min_range = 0.02
        message.max_range = 4.0
        # TODO 2: Set the measured distance to 0.75 m.
        # TODO 3: Publish message and log its distance.
        raise NotImplementedError('Fill TODO 2 and 3 in send_distance')


def main():
    rclpy.init()
    node = RangeTalker()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()
