import socket
import json
import threading
import time


class TCPClient:

    def __init__(self, host, port, on_message):
        self.host = host
        self.port = port
        self.on_message = on_message

        self.sock = None
        self.running = False
        self.send_lock = threading.Lock()

    def connect(self):
        while self.running:
            try:
                print(f"Connecting to {self.host}:{self.port}...")

                self.sock = socket.create_connection(
                    (self.host, self.port),
                    timeout=5
                )

                self.sock.settimeout(None)

                print("TCP connection established!")

                self.receive_messages()

            except (OSError, ConnectionError) as error:
                print(f"TCP connection error: {error}")

            finally:
                if self.sock:
                    self.sock.close()
                    self.sock = None

            if self.running:
                print("Reconnecting in 3 seconds...")
                time.sleep(3)

    def start(self):
        self.running = True

        thread = threading.Thread(
            target=self.connect,
            daemon=True
        )

        thread.start()

    def send(self, message):
        if not self.sock:
            print("Cannot send: no TCP connection")
            return False

        try:
            data = json.dumps(message) + "\n"

            with self.send_lock:
                self.sock.sendall(data.encode("utf-8"))

            print(f"Sent: {message}")
            return True

        except OSError as error:
            print(f"Send failed: {error}")
            return False

    def receive_messages(self):
        buffer = ""

        while self.running and self.sock:
            data = self.sock.recv(1024)

            if not data:
                raise ConnectionError("Server disconnected")

            buffer += data.decode("utf-8")

            while "\n" in buffer:
                line, buffer = buffer.split("\n", 1)

                if not line:
                    continue

                try:
                    message = json.loads(line)
                    print(f"Received: {message}")

                    self.on_message(message)

                except json.JSONDecodeError:
                    print(f"Invalid message: {line}")

    def stop(self):
        self.running = False

        if self.sock:
            self.sock.close()