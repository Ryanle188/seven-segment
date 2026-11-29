# seven-segment module Timer class file
# Author: Hoa Thanh (Ryan) Le
#
# The Timer inherits from the Clock class (clock.py), so it reuses
# the Thread setup, blink_colon(), the got_interrupted flag,
# alarm_is_off, led_on and stop().
#
# Timer behavior (see the Exercise 8B workflow diagram):
#   - Counts down from the --timerstart value (MM:SS), once per second
#   - The colon blinks while the display shows minutes and seconds
#   - At 00:00 the LED blinks until the push button is pressed

import threading
from time import time

from .display import *
from .clock import Clock


class Timer(Clock):
    """Timer (countdown) mode for the seven-segment clock display.

    Transition variables:
        time_left      -- seconds left, counts down 1 per second to 0
        button_pressed -- False -> True when the button stops the LED blinking
    """

    def __init__(self):
        """Create the timer. Call set_start_time() before start()."""
        super().__init__()
        self.time_left = 0
        self.button_pressed = False
        self.next_tick = 0.0     # time.time() value of the next countdown tick
        self.digits = self.get_digits(0)

    def set_start_time(self, minutes, seconds):
        """Setter: set the countdown start time from minutes and seconds."""
        self.time_left = minutes * 60 + seconds
        self.digits = self.get_digits(self.time_left)

    def get_digits(self, total_seconds):
        """Return the 4 characters for MM:SS, e.g. 125 s -> "0205".
        The colon between the 2nd and 3rd digit is blinked by blink_colon()."""
        minutes = total_seconds // 60
        seconds = total_seconds % 60
        return f"{minutes:02d}{seconds:02d}"

    def run(self):
        """Overload Thread.run: start the periodic events, then keep
        refreshing the display until Ctrl+c stops the thread."""
        self.blink_colon()     # Start blink_colon periodic event (from Clock)
        self.next_tick = time()
        self.countdown()       # Start countdown periodic event (1 s)
        self.monitor_button()  # Start button monitor periodic event
        while not self.got_interrupted:
            clock_displays(self.digits)   # Continuously display MM:SS
        clear_displays()       # Turn off all LEDs

    def countdown(self):
        """Periodic event (every 1 s): show time_left, then subtract 1.
        When time_left reaches 0, start blinking the LED."""
        if not self.got_interrupted:
            self.digits = self.get_digits(self.time_left)
            if self.time_left == 0:
                print("Timer: 00:00 reached, press the button to stop the LED")
                self.alarm_is_off = False
                self.blink_led()   # Start LED blink periodic event
                return             # Countdown is finished, do not schedule again
            self.time_left -= 1
            # Schedule the next tick 1 s after the previous one, using
            # time.time() so small delays do not add up over many seconds
            self.next_tick += 1.0
            delay = max(0.0, self.next_tick - time())
            threading.Timer(delay, self.countdown).start()

    def monitor_button(self):
        """Periodic event (every 100 ms): when the LED is blinking at 00:00
        and the button is pressed, stop the blinking."""
        if not self.got_interrupted:
            if get_button_pressed() and not self.alarm_is_off:
                print("button pressed")
                self.button_pressed = True
                self.alarm_is_off = True
                set_led(False)
            threading.Timer(0.1, self.monitor_button).start()

    def blink_led(self):
        """Periodic event (every 0.5 s): toggle the LED until the button
        is pressed, then make sure the LED is left off."""
        if not self.got_interrupted:
            if self.alarm_is_off:
                set_led(False)    # Button was pressed: stop blinking
            else:
                set_led(self.led_on)
                self.led_on = not self.led_on
                threading.Timer(0.5, self.blink_led).start()

    def __str__(self):
        return f"Timer Thread {self.name}, time left {self.time_left} s, display digits:'{self.digits}'"
