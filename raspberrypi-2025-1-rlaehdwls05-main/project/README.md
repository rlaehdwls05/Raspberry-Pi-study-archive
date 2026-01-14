# 거리 반응형 스마트 사운드 시스템

# 저자:20241004 김동진

## 라즈베리파이와 초음파 센서를 활용해, 사람이 가까이 다가오면 스피커에서 소리가 점점 빨라지고, 
## 멀어지면 느려지는 시스템 

## 활용 센서 및 엑추에이터

### 센서

- 초음파센서: 용도/대상과의 거리를 실시간으로 측정하고  이 값을 바탕으로 음량을 제어한다.

### 엑추에이터
- 부저: 용도/라즈베리파이에서 오디오 파일을 재생하고, 측정된 거리 값에 따라 볼륨을 동적으로 조절한다.

## MQTT 활용 방안

mqtt브로커에서 stop을 전송하면 경고음이 멈추고 start를 전송하면 다시 경고음이 시작됨


## 동작 시나리오

 장치 앞으로 다가가면 초음파 센서가 거리를 측정

거리에 따라 경고음이 가까울수록 많이 울림

50cm이상: 울리지 않음음

50~30cm: 느리게 (1.0)

30~20cm: 보통 (0.6)

20~10cm: 빠르게 (0.3)

10cm 이하: 매우 빠르게 (0.1)

MQTT 메시지로 경고음을 껏다 킬 수 있음

##  코드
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


## 활용방안
자동차가 주차할때 가까이가면 경고음이 빠르게 울려 주차하는데 도움을 줄 수 있다

