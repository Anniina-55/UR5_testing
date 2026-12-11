
from gpiozero import Button, LED
from signal import pause

button = Button(17, pull_up=True)

led = LED(27)
led2 = LED(22)

print("Waiting for button press...")

def leds_on():
    led.on()
    led2.on()

def leds_off():
    led.off()
    led2.off()

button.when_pressed = leds_on
button.when_released = leds_off

pause()
