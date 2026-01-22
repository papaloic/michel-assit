import customtkinter as ctk
import speech_recognition as sr             
import pyttsx3 as ptx
from youtube_search import YoutubeSearch as ys
import webbrowser
import threading
import subprocess
import vosk
import json


#Chargement du modèle de reconnaissance vocale
model=vosk.Model("/home/loic/Bureau/pyton/vosk-model-small-fr-0.22")
#initalisation de la reconnaissance et de la synthèse vocale

recognizer=sr.Recognizer()
engine=ptx.init()

#recherche d'une voix française
for voice in engine.getProperty('voices'):
    if "fr" in voice.languages or "french" in voice.name.lower():
        engine.setProperty('voice', voice.id)
        break

#Fonction de synthèse vocale

def speak(text):
    engine.say(text)
    engine.runAndWait()

#Fonction de reconnaissance vocale

def reconnaisance_vocale():
    with sr.Microphone() as src:
        recognizer.adjust_for_ambient_noise(src)
        print("Vous pouvez parler\n")

        try:
            audio=recognizer.listen(src)
            rec=vosk.KaldiRecognizer(model,src.SAMPLE_RATE)
            rec.AcceptWaveform(audio.get_raw_data())
            result=json.loads(rec.Result())
            command=result.get("text","")
            print("Vous avez dit: {}".format(command))
            return command.lower()
        except sr.UnknownValueError:
            speak("Je ne comprend pas. Veuillez repéter s'il vous plaît")



def exécution():
    P=True
    while P:
        command=reconnaisance_vocale()
        if not command:
            continue
        if "michel" in command and "joue" in command and "youtube" in command :
            song_name=command.replace("michel","").replace("joue","").replace("youtube","").strip()
            speak(f"recherche de {song_name} sur youtube")
            try:
                result=ys(song_name, max_results=1).to_dict()
                if result:
                    url=f"https://www.youtube.com/watch?v={result[0]['id']}"
                    speak(f"lectude de {result[0]['title']}.")
                    webbrowser.open(url)
                else:
                    speak("Aucun resultat trouvé")
            except sr.RequestError:
                speak("Je ne parviens pas à me connecter à internet. Veuillez vérifier vôtre connection internet")
                return ""
        elif "michel" in command and "ouvre" in command:
            app=command.replace("michel","").replace("ouvre", "").strip()
            try:
                speak(f"ouverture de {app}")
                subprocess.Popen([app])
            except :
                speak(f"impossible d'ouvrir {app}")
        elif "michel" and "joue" in command :
            fichier=command.replace("michel","").replace("joue","").strip()
            chemin=f"/home/loic/Téléchargements/VideoDownloader/{fichier}"
            try:
                speak(f"Lecture de {fichier}")
                subprocess.Popen(["vlc",chemin])
            except:
                speak(f"impossible de lire {fichier}")
        elif "michel" and "ouvre" and "youtube" in command :
            speak("ouverture de youtube")
            webbrowser.open("https://www.youtube.com/")
        elif "michel" and "ferme" in command:
            appf=command.replace("michel","").replace("ferme","").strip()
            speak(f"fermeture de {appf}")
            try:
                subprocess.Popen(["pkill","-f",appf])
            except:
                speak("impossible de fermer l'application")
        elif "michel" in command and "arrête" in command:
            speak("fermeture de l'application. Aureoir")
            P=False
            window.quit()
        else:
            speak("je ne sais pas ce que vous me demandez de faire")

        

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

window=ctk.CTk()
window.title("MICHEL ASSISTANT")
window.geometry("600x400")

labelP=ctk.CTkLabel(window, text="Bienvenu sur 'MICHEL ASSIST', vôtre assistant vocal pour vous faciliter la vie", font=("Arial",16))
labelP.pack(pady=30)

activer=ctk.CTkButton(window, text="ACTIVER", command=lambda:threading.Thread(target=exécution,daemon=True).start(), font=("Helvetica",16), height=50, width=200)
activer.pack(pady=20)

désactiver=ctk.CTkButton(window, text="DESACTIVER", command=window.quit, font=("Helvetica",20), height=50, width=200, fg_color="red")
désactiver.pack(pady=40)

window.mainloop()