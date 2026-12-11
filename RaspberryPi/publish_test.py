
import json
import time
import paho.mqtt.client as mqtt

from config import (
    MQTT_BROKER,
    MQTT_PORT,
    MQTT_USERNAME,
    MQTT_PASSWORD,
    MQTT_ORDER_TOPIC
)


def on_connect(client, userdata, flags, reason_code, properties):

    if reason_code == 0:
        print("Connected to MQTT broker.")
    else:
        print("MQTT connection failed:", reason_code)


client = mqtt.Client(
    callback_api_version=mqtt.CallbackAPIVersion.VERSION2
)

client.username_pw_set(
    MQTT_USERNAME,
    MQTT_PASSWORD
)

client.on_connect = on_connect

print("Connecting to MQTT broker...")

client.connect(
    MQTT_BROKER,
    MQTT_PORT,
    keepalive=60
)

client.loop_start()

# Wait for connection
time.sleep(2)

# Test order
order = {
    "table": 1,
    "sandwich": 1
}

payload = json.dumps(order)

print("\nPublishing test order...")
print("Topic:", MQTT_ORDER_TOPIC)
print("Payload:", payload)

result = client.publish(
    MQTT_ORDER_TOPIC,
    payload,
    qos=1
)

result.wait_for_publish(timeout=5)

if result.is_published():
    print("\nTest order published successfully!")
else:
    print("\nPublishing failed or timed out.")

client.loop_stop()
client.disconnect()
