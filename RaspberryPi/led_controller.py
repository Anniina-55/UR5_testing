
from gpiozero import LED
from threading import Timer, Lock
from config import LED_PIN, LED_DURATION


class LEDController:

    def __init__(self):
        self.led = LED(LED_PIN)
        self.timer = None
        self.lock = Lock()

    def turn_on(self):

        with self.lock:

            if self.timer is not None:
                self.timer.cancel()

            self.led.on()

            print(f"LED ON for {LED_DURATION} seconds.")

            self.timer = Timer(
                LED_DURATION,
                self.turn_off
            )

            self.timer.start()

    def turn_off(self):

        with self.lock:
            self.led.off()
            self.timer = None

        print("LED OFF.")

    def close(self):

        with self.lock:

            if self.timer is not None:
                self.timer.cancel()
                self.timer = None

            self.led.off()
            self.led.close()

        print("LED controller closed...")
