"""Geometry shared by the simulator and the waypoint controller."""

from dataclasses import dataclass
from math import atan2, cos, hypot, inf, isfinite, sin, sqrt

ROOM_WIDTH_M = 5.0
ROOM_HEIGHT_M = 4.0
SENSOR_OFFSET_M = 0.10
MIN_RANGE_M = 0.02
MAX_RANGE_M = 4.0
OBSTACLE_X_M = 1.6
OBSTACLE_Y_M = 0.5
OBSTACLE_RADIUS_M = 0.15

TICK_SECONDS = 0.1
DATA_TIMEOUT_SECONDS = 0.5
ARRIVAL_TOLERANCE_M = 0.10
HEADING_TOLERANCE_RAD = 0.08


@dataclass
class Pose:
    x: float = 0.5
    y: float = 0.5
    yaw: float = 0.0


def wrap_angle(angle):
    """Return the equivalent heading in [-pi, pi]."""
    return atan2(sin(angle), cos(angle))


def inside_room(x, y):
    return 0.0 < x < ROOM_WIDTH_M and 0.0 < y < ROOM_HEIGHT_M


def in_obstacle(x, y):
    return hypot(x - OBSTACLE_X_M, y - OBSTACLE_Y_M) <= OBSTACLE_RADIUS_M


def range_ahead(pose, obstacle_enabled):
    """Measure the first wall or obstacle along the sensor's forward ray."""
    dx, dy = cos(pose.yaw), sin(pose.yaw)
    x = pose.x + SENSOR_OFFSET_M * dx
    y = pose.y + SENSOR_OFFSET_M * dy
    if not inside_room(x, y) or (obstacle_enabled and in_obstacle(x, y)):
        return -inf

    distances = []
    if abs(dx) > 1e-9:
        distances.append(((ROOM_WIDTH_M if dx > 0 else 0.0) - x) / dx)
    if abs(dy) > 1e-9:
        distances.append(((ROOM_HEIGHT_M if dy > 0 else 0.0) - y) / dy)

    if obstacle_enabled:
        offset_x, offset_y = OBSTACLE_X_M - x, OBSTACLE_Y_M - y
        forward = offset_x * dx + offset_y * dy
        sideways = offset_x * dy - offset_y * dx
        if forward >= 0.0 and abs(sideways) <= OBSTACLE_RADIUS_M:
            distances.append(forward - sqrt(OBSTACLE_RADIUS_M**2 - sideways**2))

    distance = min(distances)
    if distance < MIN_RANGE_M:
        return -inf
    if distance > MAX_RANGE_M:
        return inf
    return distance


def motion_toward(pose, x, y, speed, turn_speed):
    """Return linear speed, angular speed, and remaining distance."""
    dx, dy = x - pose.x, y - pose.y
    distance = hypot(dx, dy)
    if distance <= ARRIVAL_TOLERANCE_M:
        return 0.0, 0.0, distance

    error = wrap_angle(atan2(dy, dx) - pose.yaw)
    if abs(error) > HEADING_TOLERANCE_RAD:
        return 0.0, turn_speed if error > 0.0 else -turn_speed, distance
    return speed, 0.0, distance


def valid_range(distance, minimum, maximum):
    return (
        isfinite(minimum) and isfinite(maximum)
        and 0.0 <= minimum <= maximum
        and (distance in (-inf, inf) or minimum <= distance <= maximum)
    )
