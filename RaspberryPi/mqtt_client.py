
import paho.mqtt.client as mqtt
import json

from config import (
    MQTT_BROKER,
    MQTT_PORT,
    MQTT_USERNAME,
    MQTT_PASSWORD,
    MQTT_ORDER_TOPIC,
    MQTT_ORDER_READY
)


class MQTTClient:

    def __init__(self, order_queue):

        self.order_queue = order_queue

        self.client = mqtt.Client(
            callback_api_version=mqtt.CallbackAPIVersion.VERSION2
        )

        self.client.username_pw_set(
            MQTT_USERNAME,
            MQTT_PASSWORD
        )

        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message

    def connect(self):

        print("Connecting to MQTT broker...")

        self.client.connect(
            MQTT_BROKER,
            MQTT_PORT,
            keepalive=60
        )

        self.client.loop_start()

    def on_connect(self, client, userdata, flags, reason_code, properties):

        if reason_code == 0:

            print("MQTT connected successfully!")

            client.subscribe(MQTT_ORDER_TOPIC, qos=1)
            client.subscribe(MQTT_ORDER_READY, qos=1)
            print("Subscribed to:", MQTT_ORDER_TOPIC)
            print("Subscribed to: ", MQTT_ORDER_READY)

        else:
            print("MQTT connection failed:", reason_code)

    def on_message(self, client, userdata, msg):

        print("\nMQTT message received")
        print("Topic:", msg.topic)

        try:

            payload = json.loads(
                msg.payload.decode("utf-8")
            )

            print("Payload:", payload)

            # Ignore completion messages
            if payload.get("status") == "completed":
                print("Completion message ignored.")
                return

            # Validate incoming order
            if "table" not in payload or "sandwich" not in payload:
                print("Invalid order: table or sandwich missing.")
                return

            # Add new order to processing queue
            self.order_queue.put(payload)

        except (UnicodeDecodeError, json.JSONDecodeError) as error:

            print("Invalid MQTT payload:", error)

    def publish_completed(self, table, sandwich):

        message = {
            "table": table,
            "sandwich": sandwich,
            "status": "completed"
        }

        result = self.client.publish(
            MQTT_ORDER_READY,
            json.dumps(message),
            qos=1
        )

        result.wait_for_publish(timeout=5)

        if result.rc == mqtt.MQTT_ERR_SUCCESS:

            print("Completion message published to NAO")
            print("Topic:", MQTT_ORDER_READY)
            print("Payload:", message)

            return True

        print("MQTT publish failed:", result.rc)

        return False

    def disconnect(self):

        self.client.loop_stop()
        self.client.disconnect()

        print("MQTT disconnected.")
