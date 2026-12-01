from stop_policy import velocity_for


def test_no_reading():
    assert velocity_for(None, 0.1) == (0.0, 'sensor_timeout')


def test_data_at_timeout():
    assert velocity_for(0.8, 0.5) == (0.0, 'sensor_timeout')


def test_obstacle_at_limit():
    assert velocity_for(0.30, 0.1) == (0.0, 'obstacle')


def test_clear():
    assert velocity_for(0.31, 0.1) == (0.25, 'clear')
