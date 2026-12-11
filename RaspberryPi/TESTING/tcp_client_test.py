import socket
import time
from gpiozero import Button

# Laptop Wi-Fi address
LAPTOP_IP = "192.168.1.116"
LAPTOP_PORT = 5000

# Raspberry Pi button
BUTTON_PIN = 17

client = None


def connect_to_laptop():
    global client

    while client is None:
        try:
            print(f"Connecting to laptop {LAPTOP_IP}:{LAPTOP_PORT}...")

            client = socket.create_connection(
                (LAPTOP_IP, LAPTOP_PORT),
                timeout=5
            )

            print("TCP connection established!")

        except OSError as error:
            print(f"Connection failed: {error}")
            client = None
            time.sleep(3)


def button_pressed():
    global client

    print("Button pressed!")

    if client is None:
        print("No TCP connection to laptop!")
        return

    try:
        client.sendall(b"BUTTON_PRESSED\n")
        print("BUTTON_PRESSED sent to laptop")

    except OSError as error:
        print(f"Could not send message: {error}")

        client.close()
        client = None


def main():
    global client

    print("Raspberry Pi TCP button test")
    print(f"Laptop: {LAPTOP_IP}:{LAPTOP_PORT}")
    print(f"Button: GPIO{BUTTON_PIN}")

    connect_to_laptop()

    button = Button(
        BUTTON_PIN,
        pull_up=True,
        bounce_time=0.3
    )

    button.when_pressed = button_pressed

    print("Ready. Press the button.")

    try:
        while True:
            if client is None:
                connect_to_laptop()

            time.sleep(0.5)

    except KeyboardInterrupt:
        print("Stopping...")

    finally:
        if client is not None:
            client.close()


if __name__ == "__main__":
    main()
