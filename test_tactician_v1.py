from pytest import approx

from tactician_v1 import choose_gate, favored_side, gate_bias, line_bias, wrap


def test_wrap():
    assert wrap(340) == -20
    assert wrap(20) == 20
    assert wrap(-200) == 160
    assert wrap(720) == 0


def test_line_bias():
    # Square line (boat to pin) is wind + 270, the starboard reading down the line.
    assert line_bias(wind_from=0, boat_to_pin=270) == approx(0)
    assert line_bias(wind_from=0, boat_to_pin=250) == approx(20)    # boat favored
    assert line_bias(wind_from=0, boat_to_pin=290) == approx(-20)   # pin favored
    assert line_bias(wind_from=350, boat_to_pin=260) == approx(0)   # wraps past north


def test_gate_bias_starboard_reading():
    # Starboard reading along the gate + 90 gives the square wind.
    assert gate_bias(wind_from=0, reading=270) == approx(0)
    assert gate_bias(wind_from=0, reading=250) == approx(20)    # right mark upwind
    assert gate_bias(wind_from=0, reading=290) == approx(-20)   # left mark upwind


def test_favored_side_is_where_the_wind_has_shifted():
    # Mark at 0 with a square line: wind from 50 is a 50 deg right shift -> right side.
    assert favored_side(wind_from=50, top_bearing=0) == ("right", 50)
    assert favored_side(wind_from=340, top_bearing=0) == ("left", 20)
    assert favored_side(wind_from=0, top_bearing=0) == ("either", 0)


def test_gain_by_hand():
    # 100 m gate biased 30 deg: right mark 50 m upwind.
    # 10 kt wind: upwind VMG 2.364 m/s, downwind VMG 3.564 m/s -> 21.15 + 14.03 s.
    mark, offset, gain = choose_gate(bias=30, width=100, wind_speed=10, side="either", tack_penalty=6)
    assert mark == "right"
    assert offset == approx(50)
    assert gain == approx(35.2, abs=0.1)


def test_square_gate_takes_the_mark_toward_your_side():
    assert choose_gate(0, 100, 10, "left", 6)[0] == "left"
    assert choose_gate(0, 100, 10, "either", 6)[0] == "either"


def test_upwind_mark_wins_when_it_is_worth_more_than_a_tack():
    assert choose_gate(30, 100, 10, "left", 6)[0] == "right"   # 35 s gain > 6 s tack
    assert choose_gate(2, 100, 10, "left", 6)[0] == "left"     # ~2 s gain < 6 s tack
