from gpiozero import Button, LED
from signal import pause

button = Button(17, pull_up=True)
led = LED(27)

print("Waiting for button press...")

button.when_pressed = led.on

button.when_released = led.off

pause()
