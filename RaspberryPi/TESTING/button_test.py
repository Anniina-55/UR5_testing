import time
from gpiozero import Button
from signal import pause

# GPIO17 is the broadcom pin number
# that corresponds to physical pin 11 on the RaspPi board
my_btn = Button(17, pull_up=True, bounce_time=0.1)

print("Waiting for button press...")
print("Button pin:", my_btn.pin)

def button_press(button):
    print("Button pressed")

# register callback func for built-in btn press event
my_btn.when_pressed = button_press

# keep program running and wait for button events
pause()

