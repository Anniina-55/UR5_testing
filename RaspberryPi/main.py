
from queue import Queue, Empty
from threading import Thread, Event

from mqtt_client import MQTTClient
from tcp_client import TCPClient
from led_controller import LEDController


def process_orders(order_queue, mqtt_client, tcp_client,
                   led_controller, stop_event):

    print("Order processing started.")

    while not stop_event.is_set():

        try:
            order = order_queue.get(timeout=1)

        except Empty:
            continue

        try:
            # Read order data received from NAO
            table = order["table"]
            sandwich = order["sandwich"]

            print("\n--- NEW SANDWICH ORDER ---")
            print("Table:", table)
            print("Sandwich:", sandwich)

            # Send order to laptop and wait for UR completion
            response = tcp_client.send_order(table, sandwich)

            if response is None:
                print("No response from laptop. Order failed.")
                continue

            if (
                response.get("status") == "completed"
                and response.get("table") == table
                and response.get("sandwich") == sandwich
            ):

                print("UR program completed successfully.")

                # Publish completion to NAO using the same MQTT topic
                published = mqtt_client.publish_completed(table, sandwich)

                if published:
                    print("Order completion sent to NAO")
                    # Turn LED on for 10 seconds
                    led_controller.turn_on()
                else:
                    print("Couldn't publish completion message to NAO")

            else:
                print("Order wasn't completed successfully.")
                print("Response:", response)

        except (KeyError, TypeError) as error:
            print("Invalid order data:", error)

        except Exception as error:
            print("Order processing error:", error)

        finally:
            order_queue.task_done()


def main():

    print("Starting Raspberry Pi order system...")

    order_queue = Queue()
    stop_event = Event()

    mqtt_client = MQTTClient(order_queue)
    tcp_client = TCPClient()
    led_controller = LEDController()

    worker = Thread(
        target=process_orders,
        args=(
            order_queue,
            mqtt_client,
            tcp_client,
            led_controller,
            stop_event
        ),
        daemon=True
    )

    try:
        mqtt_client.connect()

        worker.start()

        print("System ready.")
        print("Waiting for sandwich orders...")

        while True:
            stop_event.wait(1)

    except KeyboardInterrupt:
        print("\nStopping Raspberry Pi order system.")

    finally:
        stop_event.set()

        mqtt_client.disconnect()
        led_controller.close()

        print("System stopped.")


if __name__ == "__main__":
    main()
