
import json
import socket

from config import LAPTOP_IP, LAPTOP_PORT


class TCPClient:

    def __init__(self, host=LAPTOP_IP, port=LAPTOP_PORT, timeout=300):
        self.host = host
        self.port = port
        self.timeout = timeout

    def send_order(self, table, sandwich):

        message = {
            "table": table,
            "sandwich": sandwich
        }

        try:
            print(f"Connecting to laptop {self.host}:{self.port}...")

            with socket.create_connection(
                (self.host, self.port),
                timeout=5
            ) as sock:

                sock.settimeout(self.timeout)

                # Send order to laptop
                sock.sendall(
                    (json.dumps(message) + "\n").encode("utf-8")
                )

                print("Order sent:", message)
                print("Waiting for UR program to finish...")

                # Receive response from laptop
                response_data = b""

                while b"\n" not in response_data:
                    chunk = sock.recv(1024)

                    if not chunk:
                        raise ConnectionError(
                            "Laptop closed connection without a response."
                        )

                    response_data += chunk

                response_line = response_data.split(b"\n", 1)[0]

                response = json.loads(
                    response_line.decode("utf-8")
                )

                print("Laptop response:", response)

                return response

        except (OSError, ValueError, ConnectionError) as error:
            print("TCP communication error:", error)
            return None
