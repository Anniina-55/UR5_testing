
from gpiozero import Button, LED
from threading import Timer
from signal import pause
import socket

# GPIO connections
button = Button(17, pull_up=True, bounce_time=0.3)
led = LED(27)

# TCP server on Ben's laptop
LAPTOP_IP = "192.168.1.116"
LAPTOP_PORT = 5000

# Timer settings
TIMER_DURATION = 10
LED_ON_TIMER = 6

timer = None
led_timer = None


def send_start_command():

    print("Connecting to laptop...")

    try:
        with socket.create_connection(
            (LAPTOP_IP, LAPTOP_PORT),
            timeout=5
        ) as tcp_socket:

            tcp_socket.sendall(b"START_ROBOT\n")
            print("START_ROBOT sent to laptop!")

            return True

    except OSError as error:
        print("TCP connection failed:", error)
        return False


def led_finished():

    led.off()
    print("LED off")


def timer_finished():

    global led_timer

    print("Timer finished! LED ON")

    led.on()

    led_timer = Timer(
        LED_ON_TIMER,
        led_finished
    )
    led_timer.start()


def button_pressed():

    global timer, led_timer

    print("\nButton pressed!")

    # Send command to laptop
    connection_success = send_start_command()

    # Stop here if connection failed
    if not connection_success:
        print("Timer will NOT start.")
        return

    # Cancel previous timers
    if timer is not None:
        timer.cancel()

    if led_timer is not None:
        led_timer.cancel()

    led.off()

    # Start timer only after successful connection
    print(f"Starting {TIMER_DURATION}s timer...")

    timer = Timer(
        TIMER_DURATION,
        timer_finished
    )
    timer.start()


button.when_pressed = button_pressed

print("Customer button system started")
print("Press the button to start the robot and sandwich order")

try:
    pause()

except KeyboardInterrupt:
    print("Stopping program")

finally:
    if timer is not None:
        timer.cancel()

    if led_timer is not None:
        led_timer.cancel()

    led.off()
    button.close()

