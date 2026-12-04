import socket

# Laptop TCP server
SERVER_HOST = "0.0.0.0"
SERVER_PORT = 5000

# UR5 Dashboard Server
UR_IP = "192.168.1.10"
UR_PORT = 29999


def get_ur_status():

    print("\nConnecting to UR5...")

    try:
        with socket.create_connection(
            (UR_IP, UR_PORT),
            timeout=5
        ) as ur_socket:

            ur_socket.settimeout(3)

            # Read greeting
            greeting = ur_socket.recv(1024).decode()
            print("UR5:", greeting.strip())

            # Ask robot status
            for command in ["robotmode", "running"]:

                ur_socket.sendall(
                    (command + "\n").encode()
                )

                response = ur_socket.recv(1024).decode()

                print(f"{command}: {response.strip()}")

    except OSError as error:
        print("UR5 connection failed:", error)


def start_server():

    server = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    server.setsockopt(
        socket.SOL_SOCKET,
        socket.SO_REUSEADDR,
        1
    )

    server.bind((SERVER_HOST, SERVER_PORT))
    server.listen(1)

    print("Laptop TCP server started")
    print(f"Listening on port {SERVER_PORT}")

    while True:

        connection, address = server.accept()

        print(f"Raspberry Pi connected: {address}")

        with connection:

            buffer = ""

            while True:

                data = connection.recv(1024)

                if not data:
                    break

                buffer += data.decode()

                while "\n" in buffer:
                    message, buffer = buffer.split("\n", 1)

                    if message == "BUTTON_PRESSED":

                        print("\nBUTTON PRESSED!")
                        print("Requesting UR5 status...")

                        get_ur_status()


if __name__ == "__main__":
    start_server()