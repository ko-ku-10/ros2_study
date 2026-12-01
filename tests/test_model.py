from math import inf, nan, pi

import pytest

from patrol_lab.model import Pose, motion_toward, range_ahead, valid_range
from patrol_lab.distance_csv import load_readings


def test_ray_sees_first_obstacle():
    start = Pose()
    assert range_ahead(start, False) == inf
    assert range_ahead(start, True) == pytest.approx(0.85)
    assert range_ahead(Pose(yaw=pi / 2), True) == pytest.approx(3.4)


def test_ray_handles_close_obstacle():
    assert range_ahead(Pose(x=1.34), True) == -inf


def test_motion_turns_then_advances_and_stops():
    assert motion_toward(Pose(), 2.5, 0.5, 0.25, 0.8) == (0.25, 0.0, 2.0)
    assert motion_toward(Pose(yaw=pi / 2), 2.5, 0.5, 0.25, 0.8) == (0.0, -0.8, 2.0)
    linear, angular, _ = motion_toward(Pose(), 0.55, 0.5, 0.25, 0.8)
    assert (linear, angular) == (0.0, 0.0)


def test_range_checks():
    assert valid_range(inf, 0.02, 4.0)
    assert valid_range(-inf, 0.02, 4.0)
    assert valid_range(0.3, 0.02, 4.0)
    assert not valid_range(nan, 0.02, 4.0)
    assert not valid_range(4.5, 0.02, 4.0)
    assert not valid_range(1.0, inf, inf)


def test_csv_requires_increasing_times_and_working_distances(tmp_path):
    sample = tmp_path / 'measurements.csv'
    sample.write_text('t_s,distance_m\n0,0.82\n0.1,0.45\n')
    assert load_readings(sample) == [(0.0, 0.82), (0.1, 0.45)]

    for readings in ('0.1,0.8\n', '0,0.8\n0,0.3\n', '0,nan\n', '0,4.5\n', '0,0.3,\n'):
        sample.write_text('t_s,distance_m\n' + readings)
        with pytest.raises(ValueError):
            load_readings(sample)
