from time import sleep
from gpiozero import Button
from gpiozero import PWMOutputDevice
button = Button(24, pull_up=False)
button_status=False
def button_pressed() :
    global button_status
    button_status=not button_status
    print("Button Pressed!!!!")
button.when_pressed = button_pressed
pwm_device =PWMOutputDevice(pin=12, frequency=100, initial_value=0.5)

tones = {
    'C4' : 261, 'D4' :294, 'E4' : 329, 'F4' : 349,
    "G4" : 392, 'A4' :440, 'B4' : 493, 'C5' : 523
}

music = ['G4', 'G4', 'A4', 'A4', 'G4', 'G4', 'E4', 'G4', 'G4', 'E4', 'E4', 'D4']
term = [0.5,0.5,0.5,0.5,0.5,0.5,1,0.5,0.5,0.5,0.5,1]

def play_music():
    while True:
        while not button_status:
            pass
        for i in range(len(music)):
            if not button_status:
                print("\nMusic off")
                break
            pwm_device.frequency=tones[music[i]]
            pwm_device.value = 0.5
            sleep(term[i])
            pwm_device.value=0
    
try :
    play_music()
except KeyboardInterrupt :
    print("I'm done!!!")