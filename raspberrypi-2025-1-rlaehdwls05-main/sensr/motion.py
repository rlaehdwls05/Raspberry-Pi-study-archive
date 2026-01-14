from gpiozero import MotionSensor, LED
from time import sleep

pir = MotionSensor(17)
led = LED(23)

def motion_detected():
    led.on()
    print("Motion detected")

def no_motion_detected():
    led.off()
    print("noMotion detected")

pir.when_motion = motion_detected

try:
    while True:
        sleep(1)
except KeyboardInterrupt:
    print("I'm done")