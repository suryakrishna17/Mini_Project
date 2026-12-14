from backend.serial_protocol import parse_serial_line


def test_parse_csv_three_four_five_values():
    r3 = parse_serial_line("3.72,1.25,32.0")
    assert r3 == {"voltage": 3.72, "current": 1.25, "battery_temp": 32.0, "ambient_temp": None}

    r5 = parse_serial_line("3.72,1.25,32.0,24.5,48.5")
    assert r5 == {
        "voltage": 3.72,
        "current": 1.25,
        "battery_temp": 32.0,
        "ambient_temp": 24.5,
        "humidity_percent": 48.5,
    }


def test_parse_json_with_cell_voltages():
    parsed = parse_serial_line(
        '{"voltage":3.70,"current":1.2,"battery_temp":31.0,"cell_voltages":[3.70,3.71,3.69]}'
    )
    assert parsed is not None
    assert parsed["cell_voltages"] == [3.70, 3.71, 3.69]


def test_reject_invalid_serial_lines():
    assert parse_serial_line("") is None
    assert parse_serial_line("3.72,1.25") is None
    assert parse_serial_line("nan,1.2,30.0") is None
    assert parse_serial_line('{"voltage":3.7,"current":1.0,"battery_temp":30,"cell_voltages":[3.7,3.7]}') is None
