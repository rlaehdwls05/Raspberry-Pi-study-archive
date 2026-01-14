from gpiozero import PWMOutputDevice
from time import sleep
pwm_device =PWMOutputDevice(pin=12, frequency=100, initial_value=0.5)

tones = {
    'C4' : 261, 'D4' :294, 'E4' : 329, 'F4' : 349,
    "G4" : 392, 'A4' :440, 'B4' : 493, 'C5' : 523
}

music = ['G4', 'G4', 'A4', 'A4', 'G4', 'G4', 'E4', 'G4', 'G4', 'E4', 'E4', 'D4']
term = [0.5,0.5,0.5,0.5,0.5,0.5,1,0.5,0.5,0.5,0.5,1]

try:
    for i in range(len(music)):
        pwm_device.frequency=tones[music[i]]
        pwm_device.value = 0.5
        sleep(term[i])
        pwm_device.value=0
finally:
    pwm_device.close()