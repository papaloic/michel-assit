import customtkinter as ctk
import speech_recognition as sr             
import pyttsx3 as ptx
from youtube_search import YoutubeSearch as ys
import webbrowser
import threading
import subprocess
import vosk
import json
import os


# Chargement du modèle de reconnaissance vocale
model = vosk.Model(r"C:\Users\papal\Desktop\old\pyton\Michel_VW\vosk-model-small-fr-0.22")

# Initialisation de la reconnaissance et de la synthèse vocale
recognizer = sr.Recognizer()
engine = ptx.init()

# Recherche d'une voix française
for voice in engine.getProperty('voices'):
    if "fr" in voice.languages or "french" in voice.name.lower():
        engine.setProperty('voice', voice.id)
        break

# Fonction de synthèse vocale
def speak(text):
    engine.say(text)
    engine.runAndWait()

# Fonction de reconnaissance vocale
def reconnaisance_vocale():
    with sr.Microphone() as src:
        recognizer.adjust_for_ambient_noise(src)
        print("Vous pouvez parler\n")

        try:
            audio = recognizer.listen(src)
            rec = vosk.KaldiRecognizer(model, src.SAMPLE_RATE)
            rec.AcceptWaveform(audio.get_raw_data())
            result = json.loads(rec.Result())
            command = result.get("text", "")
            print("Vous avez dit: {}".format(command))
            return command.lower()
        except sr.UnknownValueError:
            speak("Je ne comprend pas. Veuillez répéter s'il vous plaît")
            return ""
        except Exception as e:
            print(f"Erreur: {e}")
            return ""


def exécution():
    P = True
    while P:
        command = reconnaisance_vocale()
        if not command:
            continue
        
        # Recherche et lecture sur YouTube
        if "michel" in command and "joue" in command and "youtube" in command:
            song_name = command.replace("michel", "").replace("joue", "").replace("youtube", "").strip()
            speak(f"recherche de {song_name} sur youtube")
            try:
                result = ys(song_name, max_results=1).to_dict()
                if result:
                    url = f"https://www.youtube.com/watch?v={result[0]['id']}"
                    speak(f"lecture de {result[0]['title']}.")
                    webbrowser.open(url)
                else:
                    speak("Aucun résultat trouvé")
            except Exception as e:
                speak("Erreur lors de la recherche YouTube")
                print(f"Erreur YouTube: {e}")
        
        # Ouvrir YouTube directement
        elif "michel" in command and "ouvre" in command and "youtube" in command:
            speak("ouverture de youtube")
            webbrowser.open("https://www.youtube.com/")
        
        # Ouvrir une application
        elif "michel" in command and "ouvre" in command:
            app = command.replace("michel", "").replace("ouvre", "").strip()
            try:
                speak(f"ouverture de {app}")
                # Sous Windows, essayer d'ouvrir l'application
                os.startfile(app)
            except:
                speak(f"impossible d'ouvrir {app}")
        
        # Lire un fichier local avec VLC
        elif "michel" in command and "joue" in command:
            fichier = command.replace("michel", "").replace("joue", "").strip()
            # Adapter le chemin pour Windows
            chemin = rf"C:\Users\papal\Desktop\old\pyton\Michel_VW\videos\{fichier}"
            try:
                speak(f"Lecture de {fichier}")
                # Sous Windows, VLC peut être appelé ainsi
                subprocess.Popen([r"C:\Program Files\VideoLAN\VLC\vlc.exe", chemin])
            except:
                speak(f"impossible de lire {fichier}")
        
        # Fermer une application
        elif "michel" in command and "ferme" in command:
            appf = command.replace("michel", "").replace("ferme", "").strip()
            speak(f"fermeture de {appf}")
            try:
                # Sous Windows, utiliser taskkill au lieu de pkill
                subprocess.Popen(["taskkill", "/F", "/IM", f"{appf}.exe"])
            except:
                speak("impossible de fermer l'application")
        
        # Arrêter l'assistant
        elif "michel" in command and "arrête" in command:
            speak("fermeture de l'application. Au revoir")
            P = False
            window.quit()
        
        else:
            speak("je ne sais pas ce que vous me demandez de faire")


# Interface graphique
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

window = ctk.CTk()
window.title("MICHEL ASSISTANT")
window.geometry("600x400")

labelP = ctk.CTkLabel(
    window, 
    text="Bienvenu sur 'MICHEL ASSIST', votre assistant vocal pour vous faciliter la vie", 
    font=("Arial", 16)
)
labelP.pack(pady=30)

activer = ctk.CTkButton(
    window, 
    text="ACTIVER", 
    command=lambda: threading.Thread(target=exécution, daemon=True).start(), 
    font=("Helvetica", 16), 
    height=50, 
    width=200
)
activer.pack(pady=20)

désactiver = ctk.CTkButton(
    window, 
    text="DÉSACTIVER", 
    command=window.quit, 
    font=("Helvetica", 20), 
    height=50, 
    width=200, 
    fg_color="red"
)
désactiver.pack(pady=40)

window.mainloop()