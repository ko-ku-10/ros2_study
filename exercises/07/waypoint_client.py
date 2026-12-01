"""Send a waypoint and display its feedback and final result."""

from practice_interfaces.action import GoToWaypoint
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node


def on_feedback(message):
    distance = message.feedback.remaining_distance_m
    print(f'{distance:.2f} m remaining', flush=True)


def main():
    rclpy.init()
    node = Node('waypoint_client', namespace='/practice')
    client = ActionClient(node, GoToWaypoint, 'go_to_waypoint')
    try:
        if not client.wait_for_server(timeout_sec=5.0):
            raise RuntimeError('Start waypoint_server.py first.')
        goal = GoToWaypoint.Goal(x=4.0, y=1.0)
        # TODO: Send goal with on_feedback and wait for the response.
        # TODO: If accepted, request the result, wait, and print its reason.
        raise NotImplementedError('Send the goal and read the result')
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
