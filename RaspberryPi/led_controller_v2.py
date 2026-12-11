
from gpiozero import LED
from threading import Timer, Lock
from config import LED_PINS, LED_DURATION


class LEDController:

    def __init__(self):
        self.leds = [LED(pin) for pin in LED_PINS]
        self.timer = None
        self.lock = Lock()

    def turn_on(self):

        with self.lock:

            if self.timer is not None:
                self.timer.cancel()

            for led in self.leds:
                led.on()

            print(f"All LEDs ON for {LED_DURATION} seconds.")

            self.timer = Timer(
                LED_DURATION,
                self.turn_off
            )

            self.timer.start()

    def turn_off(self):

        with self.lock:

            for led in self.leds:
                led.off()

            self.timer = None

        print("All LEDs OFF.")

    def close(self):

        with self.lock:

            if self.timer is not None:
                self.timer.cancel()
                self.timer = None

            for led in self.leds:
                led.off()
                led.close()

        print("LED controller closed.")
