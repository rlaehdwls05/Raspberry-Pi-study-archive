from time import sleep
import json

import paho.mqtt.client as mqtt
from gpiozero import LED
import adafruit_dht
import board

dht_device = adafruit_dht.DHT22(board.D4)

def get_data():
    while True:
        try:
            temperature = dht_device.temperature
            humidity = dht_device.humidity
            return temperature, humidity
        except RuntimeError as error:
            sleep(2.0)
            continue

MY_ID = "26"

MQTT_HOST = "broker.emqx.io"
MQTT_PORT = 1883
MQTT_KEEPALIVE_INTERVAL = 60
MQTT_SUB_TOPIC = f"mobile/{MY_ID}/light"
MQTT_SUB_ALL_TOPIC = f"mobile/all/light"
MQTT_PUB_TOPIC = f"mobile/{MY_ID}/sensing"

led = LED(23)

def on_message(client, userdata, message):
    result = str(message.payload.decode("utf-8"))
    value = json.loads(result)
    action = value['action']
    print(f"action = {action}")
    if action.upper() == "ON":
        print("LED ON !!!")
        led.on()
    elif action.upper() == "OFF":
        print("LED OFF !!!")
        led.off()
    else:
        print("Illegal Argument Exception!")

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_message = on_message
client.connect(MQTT_HOST, MQTT_PORT, MQTT_KEEPALIVE_INTERVAL)
client.subscribe(MQTT_SUB_TOPIC)
client.subscribe(MQTT_SUB_ALL_TOPIC)
client.loop_start()

try:
    while True :
        temperature, humidity = get_data()
        sensing = {
            "deviceid" : MY_ID,
            "temperature" : temperature,
            "humidity" : humidity
        }
        value = json.dumps(sensing)
        client.publish(MQTT_PUB_TOPIC, value)
        print(value)

        sleep(5)
except KeyboardInterrupt:
    print("종료합니다!!")
finally:
    client.loop_stop()
    client.disconnect()