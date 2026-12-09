# Sailing Tactician

A Python tool for sailboat racing. You enter the wind and a few compass readings taken before the start, and it tells you:

- **which end of the start line** to start at,
- **which side of the course** is favored,
- **which leeward gate mark** to round.

It assumes steady wind and no current, and uses only Python's built-in `math` module.

## Running it

```
python tactician_v1.py
```

It asks seven questions, then prints three lines:

```
Wind direction: 10
Wind speed, knots: 12
Top mark bearing: 0
Start line bearing, boat to pin: 265
Gate width, meters: 100
Gate bearing, sailing along it on starboard: 275
Seconds lost per tack or gybe: 6

Start: boat end (line favored by 15 deg)
Side:  right (wind is 10 deg right of the course axis)
Gate:  right mark looking upwind (9 m farther upwind, worth 5 s)
```

## Inputs

All angles are compass degrees. Wind direction is where the wind blows from.

| Question | What to enter |
|---|---|
| Wind direction | Direction the wind is coming from |
| Wind speed | Knots |
| Top mark bearing | Bearing from the start line to the top mark (the course axis) |
| Start line bearing | Compass reading sailing down the line on starboard, boat end to pin |
| Gate width | Distance between the two gate marks, in meters |
| Gate bearing | Compass reading sailing along the gate line on starboard |
| Tack penalty | Seconds your boat loses in a tack or gybe |

## How it decides

**Start line.** Adding 90 to the starboard reading down the line gives the wind direction that would make the line square. If the real wind is to the right of that, the boat end is upwind and favored. If it's to the left, the pin is.

**Side of the course.** It compares the wind to the course axis. Wind to the right of the top mark bearing favors the right side, and wind to the left favors the left side.

**Gate.** The gate reading works the same way as the start line and shows which mark sits farther upwind. If the gate is biased by an angle, the upwind mark is `width × sin(bias)` meters closer on both the run into the gate and the beat out of it. Dividing that distance by the boat's upwind and downwind VMG turns it into seconds saved.

Rounding the right mark (looking upwind) leaves you on port heading right, and the left mark leaves you on starboard heading left. If the upwind mark also heads you toward the favored side, the program takes it. If it heads you the other way, it only takes it when the time saved is more than the tack you'd need to get back.

Boat speeds are fixed placeholder values (0.6 × wind speed upwind, 0.8 × downwind). They only affect the gate's time estimate. The start line and side calls don't use them at all.

## Tests

```
python -m pip install pytest
python -m pytest
```

`test_tactician_v1.py` has 7 tests. Each one uses inputs whose answer can be worked out by hand, covering the angle math, start line and gate bias, the favored side and the gate decision.
