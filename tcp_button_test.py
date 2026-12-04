import socket
import time
from gpiozero import Button

# sudo apt install python3-gpiozero

# Laptop connection
LAPTOP_IP = "192.168.1.116"
LAPTOP_PORT = 5000

# Button
BUTTON_PIN = 17

# TCP connection
client = None


def connect_to_laptop():
    global client

    while client is None:
        try:
            print("Connecting to laptop...")

            client = socket.create_connection(
                (LAPTOP_IP, LAPTOP_PORT),
                timeout=5
            )

            print("Connected to laptop!")

        except OSError as error:
            print(f"Connection failed: {error}")
            time.sleep(3)


def button_pressed():
    global client

    print("Button pressed!")

    try:
        client.sendall(b"BUTTON_PRESSED\n")
        print("Notification sent to laptop.")

    except OSError as error:
        print(f"Send failed: {error}")
        client.close()
        client = None


def main():
    print("Raspberry Pi button test started")

    connect_to_laptop()

    button = Button(
        BUTTON_PIN,
        pull_up=True,
        bounce_time=0.3
    )

    button.when_pressed = button_pressed

    print("Ready! Press the button.")

    try:
        while True:
            if client is None:
                connect_to_laptop()

            time.sleep(0.5)

    except KeyboardInterrupt:
        print("Stopping...")

    finally:
        if client:
            client.close()


if __name__ == "__main__":
    main()

# run with python3 tcp_button_test.py