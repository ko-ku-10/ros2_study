"""Print the room, robot pose, and current target to the terminal."""

from math import inf, pi
from os import environ

from geometry_msgs.msg import PointStamped, Twist
from nav_msgs.msg import Odometry
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile, qos_profile_sensor_data
from sensor_msgs.msg import Range
from std_msgs.msg import String

from .model import (
    OBSTACLE_X_M, OBSTACLE_Y_M, Pose, ROOM_HEIGHT_M, ROOM_WIDTH_M,
)
from .node_helpers import read_heading, run_node

COLUMNS = 20
ROWS = 8
ACTIVE_STATES = {'starting', 'turning', 'moving'}
STATUS_LABELS = {
    'ready': '待機',
    'starting': '移動準備',
    'turning': '旋回',
    'moving': '直進',
    'reached': '到着',
    'canceled': 'キャンセル',
    'obstacle': '障害物で停止',
    'sensor_timeout': '距離データが途絶えて停止',
    'odom_timeout': '位置データが途絶えて停止',
    'goal_timeout': '制限時間で停止',
}


def cell(x, y):
    column = min(COLUMNS - 1, max(0, int(x / ROOM_WIDTH_M * COLUMNS)))
    row = min(ROWS - 1, max(0, int(y / ROOM_HEIGHT_M * ROWS)))
    return column, ROWS - row - 1


def render(pose, target, obstacle):
    grid = [['.' for _ in range(COLUMNS)] for _ in range(ROWS)]
    if obstacle:
        column, row = cell(OBSTACLE_X_M, OBSTACLE_Y_M)
        grid[row][column] = '#'
    if target is not None:
        column, row = cell(*target)
        grid[row][column] = 'X'
    column, row = cell(pose.x, pose.y)
    grid[row][column] = '>^<v'[round(pose.yaw / (pi / 2.0)) % 4]
    border = '+' + '-' * COLUMNS + '+'
    return '\n'.join([border, *('|' + ''.join(row) + '|' for row in grid), border])


class Dashboard(Node):
    def __init__(self):
        super().__init__('dashboard', namespace='/patrol')
        self.obstacle = self.declare_parameter('obstacle', False).value
        self.ascii_only = environ.get('TERM') == 'linux' or environ.get('PATROL_ASCII') == '1'
        self.pose = None
        self.distance = None
        self.speed = 0.0
        self.turn_speed = 0.0
        self.target = None
        self.status = 'ready'
        self.last_key = None

        latched = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.create_subscription(Odometry, 'odom', self.on_odom, 10)
        self.create_subscription(Range, 'range', self.on_range, qos_profile_sensor_data)
        self.create_subscription(Twist, 'cmd_vel', self.on_command, 10)
        self.create_subscription(String, 'status', self.on_status, latched)
        self.create_subscription(PointStamped, 'target', self.on_target, latched)
        self.create_timer(1.0, self.display)

    def on_odom(self, message):
        data = message.pose.pose
        self.pose = Pose(data.position.x, data.position.y, read_heading(data.orientation))

    def on_command(self, message):
        self.speed = message.linear.x
        self.turn_speed = message.angular.z

    def on_range(self, message):
        self.distance = message.range

    def on_status(self, message):
        self.status = message.data

    def on_target(self, message):
        self.target = (message.point.x, message.point.y)

    def display(self):
        if self.pose is None:
            return
        target = self.target if self.status in ACTIVE_STATES else None
        key = (*cell(self.pose.x, self.pose.y), target, self.status)
        if key == self.last_key:
            return
        self.last_key = key

        if self.ascii_only:
            range_text = {None: 'waiting', inf: 'out of range', -inf: 'too close'}.get(self.distance)
            pose_label, target_label, range_label = 'Pose', 'Target', 'Range'
            speed_label, turn_label, status = 'Command', 'Turn', self.status
        else:
            range_text = {None: '未受信', inf: '測定範囲外', -inf: '近すぎて測定不可'}.get(self.distance)
            pose_label, target_label, range_label = '位置', '目的地', '前方'
            speed_label, turn_label = '速度指示', '旋回'
            status = STATUS_LABELS.get(self.status, self.status)
        if range_text is None:
            range_text = f'{self.distance:.2f} m'
        target_text = f'({target[0]:.2f}, {target[1]:.2f})' if target else '-'
        print(
            f'{render(self.pose, target, self.obstacle)}\n'
            f'{pose_label} ({self.pose.x:.2f}, {self.pose.y:.2f}) m  {target_label} {target_text}'
            f'  {range_label} {range_text}\n'
            f'{speed_label} {self.speed:.2f} m/s  {turn_label} {self.turn_speed:.2f} rad/s  {status}',
            flush=True,
        )


def main(args=None):
    run_node(Dashboard, args)
