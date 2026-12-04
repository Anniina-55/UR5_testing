from gpiozero import Button
from signal import pause


class ButtonHandler:

    def __init__(self, pin, on_press):
        self.button = Button(
            pin,
            pull_up=True,
            bounce_time=0.3
        )

        self.button.when_pressed = on_press