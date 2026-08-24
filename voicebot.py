import speech_recognition as sr
import pyttsx3

r = sr.Recognizer()
engine = pyttsx3.init()

with sr.Microphone() as source:
    print("Adjusting for noise...")
    r.adjust_for_ambient_noise(source, duration=2)

    print("Speak...")
    audio = r.listen(source)

try:
    text = r.recognize_google(audio)

    print("You:", text)

    engine.say("You said " + text)
    engine.runAndWait()

except sr.UnknownValueError:
    print("Sorry, I could not understand your speech.")

except sr.RequestError:
    print("Could not connect to speech service.")