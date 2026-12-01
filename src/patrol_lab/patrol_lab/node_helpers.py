"""Small ROS helpers shared by the executable nodes."""

from math import atan2, cos, sin

import rclpy
from rclpy.executors import ExternalShutdownException


def set_heading(quaternion, heading):
    quaternion.z = sin(heading / 2.0)
    quaternion.w = cos(heading / 2.0)


def read_heading(quaternion):
    x, y, z, w = quaternion.x, quaternion.y, quaternion.z, quaternion.w
    return atan2(2.0 * (w * z + x * y), 1.0 - 2.0 * (y * y + z * z))


def run_node(node_class, args):
    rclpy.init(args=args)
    node = None
    try:
        node = node_class()
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        if node is not None:
            node.destroy_node()
        rclpy.try_shutdown()
