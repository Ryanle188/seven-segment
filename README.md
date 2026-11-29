# Seven Segment

## Hardware Setup

### Part List

- 1 x TDCR1060M Clock Display
- 1 x 4116R-1-221-LF Resistor Array
- 4 x 330Ω Resistors
- 1 x 10kΩ Resistor
- 1 x Raspberry Pi
- 1 x Push button
- 2 x LEDs
- 1 x 40 pin Ribbon Cable-to-breadboard adapter
- 1 x 40 Pin Ribbon Cable

### Schematics

![Schematics](/res/Single_seven_segment_4.jpg)

## Software

To run the program as a clock:

1. Change directory to this one (where README.md file is),
2. Execute:
```
python -m seven-segment clock
```
or to get the usage help information:
```
python -m seven-segment -h
```

### Stopwatch mode

```
python -m seven-segment stopwatch
```

- **State A:** the display shows `000.0` (seconds) and the LED is off.
- Press and release the button -> **State B:** the display counts up in 0.1 s steps and the LED blinks every 0.5 s.
- Press and release again -> **State C:** the count stops, the elapsed time stays on the display and the LED stays on.
- Press and release again -> back to **State A** (reset to `000.0`, LED off).

### Timer mode

```
python -m seven-segment timer -t MM:SS
```

For example, `python -m seven-segment timer -t 05:00` (or `--timerstart 05:00`) counts down from 5 minutes.
Minutes can be `0`-`99` and seconds must be `00`-`59`; an invalid or missing start time prints an error.

- The display counts down once per second as minutes and seconds, with the colon blinking.
- At `00:00` the LED blinks until the button is pressed.

Press `Ctrl+c` to exit any mode.
