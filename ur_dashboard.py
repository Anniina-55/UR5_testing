# api connection

import socket


class URDashboard:

    def __init__(self, robot_ip, port=29999):
        self.robot_ip = robot_ip
        self.port = port

    def send_command(self, command):
        try:
            with socket.create_connection(
                (self.robot_ip, self.port),
                timeout=5
            ) as sock:

                sock.settimeout(5)

                # Read initial Dashboard Server greeting
                greeting = sock.recv(1024).decode("utf-8")
                print("UR:", greeting.strip())

                # Send command
                sock.sendall((command + "\n").encode("utf-8"))

                # Read response
                response = sock.recv(1024).decode("utf-8")

                print(f"Command: {command}")
                print(f"Response: {response.strip()}")

                return response.strip()

        except OSError as error:
            print(f"UR connection error: {error}")
            return None

    def start_program(self, program_path):

        # Load the program stored on the UR controller
        load_response = self.send_command(
            f"load {program_path}"
        )

        if not load_response or "Loading program" not in load_response:
            print("Program loading was not confirmed")
            return False

        # Start the loaded program
        play_response = self.send_command("play")

        if not play_response or "Starting program" not in play_response:
            print("Program start was not confirmed")
            return False

        print("UR program start command accepted")
        return True