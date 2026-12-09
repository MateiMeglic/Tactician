# Tactician v1: which end of the line, which side of the course, which gate mark.
# Steady wind, no current. Run: python tactician_v1.py
# All angles are compass degrees. Wind direction is where the wind blows FROM.
# The start line and gate bearings are both read sailing along them on starboard.

import math

KNOTS_TO_MS = 1852 / 3600  # one knot in meters per second
UPWIND_RATIO = 0.6         # arbitrary boat speed / wind speed, sailing 40 deg off the wind
DOWNWIND_RATIO = 0.8       # arbitrary boat speed / wind speed, sailing 150 deg off the wind


# Bring an angle into the range -180 to 180.
# Compass angles go around in a circle, so 340 degrees one way is the same
# as 20 degrees the other way.
def wrap(angle):
    while angle > 180:
        angle = angle - 360
    while angle <= -180:
        angle = angle + 360
    return angle


# Start line bias in degrees. Positive means the boat end is upwind.
# boat_to_pin is the starboard reading down the line. Adding 90 gives the
# wind that would make the line square.
def line_bias(wind_from, boat_to_pin):
    square_wind = boat_to_pin + 90
    return wrap(wind_from - square_wind)


# Gate bias in degrees. Positive means the right mark (looking upwind) is upwind.
# reading is the compass heading sailing along the gate ON STARBOARD only,
# same as the start line. Adding 90 gives the wind that would make it square.
def gate_bias(wind_from, reading):
    square_wind = reading + 90
    return wrap(wind_from - square_wind)


# Which side of the course is favored, and by how many degrees.
# Wind to the right of the top mark bearing favors the right side,
# wind to the left favors the left side.
def favored_side(wind_from, top_bearing):
    offset = wrap(wind_from - top_bearing)
    if offset > 0:
        side = "right"
    elif offset < 0:
        side = "left"
    else:
        side = "either"
    return side, abs(offset)


# Pick the gate mark (looking upwind). Returns the mark, how many meters
# farther upwind it is, and how many seconds that saves.
# Rounding the right mark leaves you on port heading right, the left mark
# leaves you on starboard heading left. If the upwind mark heads you away
# from your side, it has to gain more than the tack it costs to get back.
def choose_gate(bias, width, wind_speed, side, tack_penalty):
    # How much farther upwind one mark is, and how much time that saves
    offset = width * math.sin(math.radians(abs(bias)))
    up_vmg = UPWIND_RATIO * wind_speed * math.cos(math.radians(40)) * KNOTS_TO_MS
    down_vmg = DOWNWIND_RATIO * wind_speed * math.cos(math.radians(30)) * KNOTS_TO_MS
    gain = offset / up_vmg + offset / down_vmg

    # Square gate: neither mark is upwind, so pick the one that heads you to your side
    if bias == 0:
        return side, offset, gain

    if bias > 0:
        upwind_mark = "right"
    else:
        upwind_mark = "left"

    # The upwind mark also heads you the right way (or you don't care which way)
    if side == "either" or side == upwind_mark:
        return upwind_mark, offset, gain

    # The upwind mark heads you the wrong way: only worth it if it gains more than a tack
    if gain > tack_penalty:
        return upwind_mark, offset, gain
    return side, offset, gain


if __name__ == "__main__":
    wind_from = float(input("Wind direction: "))
    wind_speed = float(input("Wind speed, knots: "))
    top_bearing = float(input("Top mark bearing: "))
    boat_to_pin = float(input("Start line bearing, boat to pin: "))
    gate_width = float(input("Gate width, meters: "))
    gate_reading = float(input("Gate bearing, sailing along it on starboard: "))
    penalty = float(input("Seconds lost per tack or gybe: "))

    lb = line_bias(wind_from, boat_to_pin)
    gb = gate_bias(wind_from, gate_reading)
    side, course_shift = favored_side(wind_from, top_bearing)
    mark, offset, gain = choose_gate(gb, gate_width, wind_speed, side, penalty)

    print()

    # Start line
    if lb > 0:
        print(f"Start: boat end (line favored by {round(abs(lb))} deg)")
    elif lb < 0:
        print(f"Start: pin end (line favored by {round(abs(lb))} deg)")
    else:
        print("Start: either end (square line)")

    # Side of the course
    if side == "either":
        print("Side:  either (wind is straight down the course axis)")
    else:
        print(f"Side:  {side} (wind is {round(course_shift)} deg {side} of the course axis)")

    # Gate
    if gb > 0:
        upwind_mark = "right"
    else:
        upwind_mark = "left"

    if mark == "either":
        print("Gate:  either mark (square gate)")
    elif gb == 0:
        print(f"Gate:  {mark} mark looking upwind (square gate, and it heads you {side})")
    elif mark != upwind_mark:
        print(f"Gate:  {mark} mark looking upwind (heads you {side}; the {upwind_mark} mark is "
              f"{round(offset)} m farther upwind but only worth {round(gain)} s, less than a tack)")
    elif side == "either" or side == mark:
        print(f"Gate:  {mark} mark looking upwind ({round(offset)} m farther upwind, worth {round(gain)} s)")
    else:
        print(f"Gate:  {mark} mark looking upwind ({round(offset)} m farther upwind, worth {round(gain)} s, "
              f"more than the tack back to the {side})")
