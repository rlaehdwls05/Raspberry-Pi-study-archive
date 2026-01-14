from gpiozero import DistanceSensor, PWMOutputDevice
from gpiozero.pins.pigpio import PiGPIOFactory
from time import sleep, time
import json
import paho.mqtt.client as mqtt

# 설정
MY_ID = "26"
MQTT_HOST = "broker.emqx.io"
MQTT_PORT = 1883
MQTT_TOPIC = f"mobile/{MY_ID}/distance"

# 핀 설정
factory = PiGPIOFactory()
sensor = DistanceSensor(echo=19, trigger=13, pin_factory=factory)
buzzer = PWMOutputDevice(pin=12, frequency=1000, initial_value=0, pin_factory=factory)

# 상태 플래그
stop_beep = False

# MQTT 메시지 수신 처리
def on_message(client, userdata, msg):
    global stop_beep
    try:
        payload = json.loads(msg.payload.decode("utf-8"))
        if payload.get("type") == "command":
            command = payload.get("command", "").strip().lower()
            if command == "stop":
                stop_beep = True
                print("경고음 중지 (stop 명령 수신)")
            elif command == "start":
                stop_beep = False
                print("경고음 재개 (start 명령 수신)")
    except Exception as e:
        print(f"[오류] MQTT 메시지 파싱 실패: {e}")

# MQTT 설정
client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_message = on_message
client.connect(MQTT_HOST, MQTT_PORT, 60)
client.subscribe(MQTT_TOPIC)
client.loop_start()

# 경고음 재생
def play_warning_beep(distance):
    global stop_beep
    if stop_beep:
        return

    if distance < 10:
        interval = 0.1
    elif distance < 20:
        interval = 0.3
    elif distance < 30:
        interval = 0.6
    elif distance < 50:
        interval = 1.0
    else:
        return

    buzzer.value = 0.1
    sleep(0.1)
    buzzer.value = 0

    for _ in range(int(interval / 0.05)):
        if stop_beep:
            break
        sleep(0.05)

# 실행 루프 (거리 출력 포함)
try:
    print(" 경고음 시스템 시작 (3초마다 거리 출력)")
    last_print_time = time()
    while True:
        current = round(sensor.distance * 100, 2)  # cm 단위

        # 3초마다 거리 출력
        if time() - last_print_time >= 3:
            print(f" 현재 거리: {current} cm")
            last_print_time = time()

        play_warning_beep(current)
        sleep(0.1)

except KeyboardInterrupt:
    print(" 종료합니다...")

finally:
    client.loop_stop()
    client.disconnect()
    buzzer.close()
