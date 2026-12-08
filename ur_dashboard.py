# api connection
import time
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

                # Send command, all commands end with newline character
                sock.sendall((command + "\n").encode("utf-8"))

                # Read response
                response = sock.recv(1024).decode("utf-8")

                print(f"Command: {command}")
                print(f"Response: {response.strip()}")
                # return response without leading/trailing whitespace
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

        #Wait until program starts running
        print("\nWaiting for UR program to start...")

        program_started = False
        start_timeout = time.time() + 15

        while time.time() < start_timeout:
            state = self.send_command("programState")
            if state is None:
                return False
            # convert to uppercase for comparison
            state = state.upper()

            if "PLAYING" in state:
                program_started = True
                print("UR program is running.")
                break

            if "PAUSED" in state:
                print("UR program is paused.")

            time.sleep(0.5)

        if not program_started:
            print("UR program not started within timeout.")
            return False

        # wait until program finishes 
        print("\nWaiting for UR program to finish...")

        execution_timeout = time.time() + 300

        while time.time() < execution_timeout:
            # check program state
            state = self.send_command("programState")

            if state is None:
                return False
            
            state = state.upper()

            if "STOPPED" in state:
                print("UR program finished, sandwich is ready")
                return True

            if "PAUSED" in state:
                print("UR program is paused, waiting...")

            time.sleep(0.5)

        print("UR program execution timed out.")
        return False
