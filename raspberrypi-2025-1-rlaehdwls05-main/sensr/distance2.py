from gpiozero import DistanceSensor
from gpiozero.pins.pigpio import PiGPIOFactory

from time import sleep

factory =PiGPIOFactory()

sensor = DistanceSensor(echo=19, trigger=13, pin_factory=factory)

try:
    while True:
        distance=sensor.distance
        print(f"Distance: {round(distance*100,2)} cm")
        sleep(1)
except KeyboardInterrupt:
    print("I'm done")