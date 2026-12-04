# main program to initialize the TCP/MQTT connection 
# and start program execution over dashboard server api


from gpiozero import Button
from signal import pause

from config import BUTTON_PIN, LAPTOP_IP, LAPTOP_PORT
from tcp_client import TCPClient


tcp_client = TCPClient(
    LAPTOP_IP,
    LAPTOP_PORT
)


def button_pressed():

    print("Button pressed!")

    tcp_client.send("START_ROBOT")


def main():

    print("Starting customer button system")

    # Connect to laptop
    tcp_client.connect()

    # Initialize physical button
    button = Button(
        BUTTON_PIN,
        pull_up=True,
        bounce_time=0.3
    )

    button.when_pressed = button_pressed

    print("System ready. Press the button.")

    try:
        pause()

    except KeyboardInterrupt:
        print("Stopping program")

    finally:
        tcp_client.close()


if __name__ == "__main__":
    main()