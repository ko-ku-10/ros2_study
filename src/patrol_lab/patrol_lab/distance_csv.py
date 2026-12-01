"""Replay timestamped distance measurements from a CSV file as ROS messages."""

import csv
from math import isfinite
from pathlib import Path
from time import monotonic

from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Range

from .model import MAX_RANGE_M, MIN_RANGE_M
from .node_helpers import run_node


def load_readings(path):
    readings = []
    with Path(path).expanduser().open(encoding='utf-8-sig', newline='') as source:
        rows = csv.DictReader(source)
        if rows.fieldnames != ['t_s', 'distance_m']:
            raise ValueError('CSV header must be t_s,distance_m')
        for row in rows:
            try:
                sample_time = float(row['t_s'])
                distance = float(row['distance_m'])
            except (TypeError, ValueError) as exc:
                raise ValueError(f'CSV line {rows.line_num} must contain two numbers') from exc
            if (
                None in row or not isfinite(sample_time)
                or (readings and sample_time <= readings[-1][0])
                or (not readings and sample_time != 0.0)
                or not MIN_RANGE_M <= distance <= MAX_RANGE_M
            ):
                raise ValueError(f'Invalid timestamp or distance in CSV line {rows.line_num}')
            readings.append((sample_time, distance))
    if not readings:
        raise ValueError('CSV must contain at least one measurement')
    return readings


class DistanceCsv(Node):
    def __init__(self):
        super().__init__('distance_csv', namespace='/patrol')
        csv_path = self.declare_parameter('csv_path', '').value
        self.readings = load_readings(csv_path)
        self.started_at = None
        self.next_index = 0
        self.publisher = self.create_publisher(Range, 'range', qos_profile_sensor_data)
        self.timer = self.create_timer(0.01, self.publish_due_readings)
        self.get_logger().info(f'Loaded {len(self.readings)} distance readings from {csv_path}.')

    def publish_due_readings(self):
        if self.started_at is None:
            if self.publisher.get_subscription_count() == 0:
                return
            self.started_at = monotonic()

        elapsed = monotonic() - self.started_at
        while self.next_index < len(self.readings):
            sample_time, distance = self.readings[self.next_index]
            if sample_time > elapsed:
                return
            message = Range()
            message.header.stamp = self.get_clock().now().to_msg()
            message.header.frame_id = 'range_link'
            message.radiation_type = Range.INFRARED
            message.min_range = MIN_RANGE_M
            message.max_range = MAX_RANGE_M
            message.range = distance
            self.publisher.publish(message)
            self.next_index += 1

        self.timer.cancel()
        self.get_logger().info('End of CSV. No further distances will be published.')


def main(args=None):
    run_node(DistanceCsv, args)
