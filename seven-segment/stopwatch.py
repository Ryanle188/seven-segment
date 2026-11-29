# seven-segment module Stopwatch class file
# Author: Hoa Thanh (Ryan) Le
#
# The Stopwatch inherits from the Clock class (clock.py), so it reuses
# the Thread setup, the got_interrupted flag, led_on and stop().
#
# Stopwatch states (see the Exercise 8B workflow diagram):
#   State A: display shows 000.0, LED off
#   State B: display counts up every 100 ms, LED blinks every 0.5 s
#   State C: display holds the elapsed time, LED stays on
# Each button press AND release moves to the next state: A -> B -> C -> A

from threading import Timer
from time import time

from .display import *
from .clock import Clock


class Stopwatch(Clock):
    """Stopwatch mode for the seven-segment clock display.

    Transition variables:
        state   -- 'A', 'B' or 'C' (changes on each button press/release)
        elapsed -- seconds counted so far (counts up in B, held in C,
                   reset to 0.0 in A)
    """

    def __init__(self):
        """Start in state A: 000.0 on the display and the LED off."""
        super().__init__()
        self.state = 'A'
        self.elapsed = 0.0
        self.start_time = 0.0            # time.time() value when counting started
        self.button_was_pressed = False  # last button reading, to detect a release
        self.digits = self.get_digits(0.0)

    def run(self):
        """Overload Thread.run: start the periodic events, then keep
        refreshing the display until Ctrl+c stops the thread."""
        self.monitor_button()  # Start button monitor periodic event
        self.count_up()        # Start count up periodic event (100 ms)
        self.blink_led()       # Start LED blink periodic event (0.5 s)
        while not self.got_interrupted:
            # Decimal point after the 3rd digit, so "0000" shows as 000.0
            activate_displays(self.digits, decimal_point=[False, False, True, False])
        clear_displays()       # Turn off all LEDs

    def get_digits(self, seconds):
        """Return the 4 characters to display for a time in seconds.

        The time is shown in tenths of a second, with leading zeros,
        e.g. 12.3 s -> 123 tenths -> "0123" (shown as 012.3).
        After 999.9 s the display rolls over to 000.0.
        """
        tenths = int(seconds * 10) % 10000
        return f"{tenths:04d}"

    def monitor_button(self):
        """Periodic event (every 50 ms): look for a button press followed
        by a release, then move to the next state."""
        if not self.got_interrupted:
            pressed = get_button_pressed()
            if self.button_was_pressed and not pressed:
                self.next_state()   # Button was pressed and is now released
            self.button_was_pressed = pressed
            Timer(0.05, self.monitor_button).start()

    def next_state(self):
        """Change state: A -> B -> C -> A, and update elapsed and the LED."""
        if self.state == 'A':
            # Start counting up from 0.0
            self.start_time = time()
            self.elapsed = 0.0
            self.led_on = True
            self.state = 'B'
            print("Stopwatch: state B (counting)")
        elif self.state == 'B':
            # Stop counting, hold the elapsed time, LED stays on
            self.elapsed = time() - self.start_time
            self.digits = self.get_digits(self.elapsed)
            self.state = 'C'
            set_led(True)
            print(f"Stopwatch: state C (stopped at {self.elapsed:.1f} s)")
        else:
            # Reset to 000.0 and turn the LED off (same as state A)
            self.elapsed = 0.0
            self.digits = self.get_digits(0.0)
            self.state = 'A'
            set_led(False)
            print("Stopwatch: state A (reset)")

    def count_up(self):
        """Periodic event (every 100 ms): in state B, update the elapsed
        time. The time comes from time.time(), so the LED blinking
        never makes the count drift."""
        if not self.got_interrupted:
            if self.state == 'B':
                self.elapsed = time() - self.start_time
                self.digits = self.get_digits(self.elapsed)
            Timer(0.1, self.count_up).start()

    def blink_led(self):
        """Periodic event (every 0.5 s): set the LED for the current state.
        State B toggles the LED (blink), state C keeps it on and
        state A keeps it off."""
        if not self.got_interrupted:
            if self.state == 'B':
                set_led(self.led_on)
                self.led_on = not self.led_on
            elif self.state == 'C':
                set_led(True)
            else:
                set_led(False)
            Timer(0.5, self.blink_led).start()

    def __str__(self):
        return f"Stopwatch Thread {self.name}, state {self.state}, display digits:'{self.digits}'"
