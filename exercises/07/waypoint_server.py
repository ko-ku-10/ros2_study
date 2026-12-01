"""Practice an action server with a short, simulated countdown."""

from math import hypot
from time import sleep

from practice_interfaces.action import GoToWaypoint
import rclpy
from rclpy.action import ActionServer, CancelResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node


class WaypointServer(Node):
    def __init__(self):
        super().__init__('waypoint_server', namespace='/practice')
        self.server = ActionServer(
            self, GoToWaypoint, 'go_to_waypoint',
            execute_callback=self.execute,
            cancel_callback=lambda _handle: CancelResponse.ACCEPT,
            callback_group=ReentrantCallbackGroup(),
        )

    def execute(self, goal_handle):
        distance = hypot(goal_handle.request.x, goal_handle.request.y)
        for step in range(20):
            # TODO: Return a canceled result if the client asked to cancel.
            remaining = distance * (20 - step) / 20
            # TODO: Publish a GoToWaypoint.Feedback with remaining_distance_m.
            sleep(0.2)
        # TODO: Mark the goal as succeeded and return reason='reached'.
        raise NotImplementedError('Finish the feedback and result in execute')


def main():
    rclpy.init()
    node = WaypointServer()
    executor = MultiThreadedExecutor(num_threads=2)
    executor.add_node(node)
    try:
        executor.spin()
    except KeyboardInterrupt:
        pass
    finally:
        executor.shutdown()
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
