
from gpiozero import Button, LED
from signal import pause
from threading import Timer


# GPIO connections
button = Button(17, pull_up=True)
led = LED(27)

# Timer duration in seconds
TIMER_DURATION = 5 # e.g. 3mins = 180
# how long led stays on
LED_ON_TIMER = 4

timer = None
led_timer = None

def led_finished():
    led.off()
    print("LED off")

def timer_finished():
    global led_timer

    print("Timer finished! LED ON")
    led.on()

    # turn led off after set time
    led_timer = Timer(LED_ON_TIMER, led_finished)
    led_timer.start()

def button_pressed():
    global timer, led_timer

    # Cancel previous timer if it exists
    if timer is not None:
        timer.cancel()

    if led_timer is not None:
        led_timer.cancel()

    # Turn LED off
    led.off()

    print(f"Button pressed! Starting {TIMER_DURATION}s timer...")

    # Start new timer
    timer = Timer(TIMER_DURATION, timer_finished)
    timer.start()

# Button event
button.when_pressed = button_pressed

print("Press the button to start the timer...")

pause()
