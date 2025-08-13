import speech_recognition as sr
import threading
import queue
import time

class VoiceInterface:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.microphone = sr.Microphone()
        self.is_listening = False
        self.audio_queue = queue.Queue()
        
        # Calibrer le micro pour le bruit ambiant
        self._calibrate_microphone()
    
    def _calibrate_microphone(self):
        """Calibre le microphone pour le bruit ambiant"""
        print("🎤 Calibrage du microphone...")
        with self.microphone as source:
            self.recognizer.adjust_for_ambient_noise(source, duration=2)
        
    
    def start_listening(self):
        """Démarre l'écoute en arrière-plan"""
        if self.is_listening:
            print("⚠️ L'écoute est déjà active")
            return
        
        self.is_listening = True
        print("🎤 Démarrage de l'écoute vocale...")
        print("💬 Parlez maintenant...")
        
        # Démarrer l'écoute en arrière-plan
        self.recognizer.listen_in_background(
            self.microphone, 
            self._audio_callback,
            phrase_time_limit=5
        )
    
    def stop_listening(self):
        """Arrête l'écoute"""
        self.is_listening = False
        print("🔇 Écoute vocale arrêtée")
    
    def _audio_callback(self, recognizer, audio):
        """Callback appelé quand de l'audio est détecté"""
        if self.is_listening:
            self.audio_queue.put(audio)
    
    def get_speech_text(self, timeout=1):
        """Récupère et convertit l'audio en texte"""
        try:
            # Récupérer l'audio de la queue
            audio = self.audio_queue.get(timeout=timeout)
            
            print("🔄 Traitement de la parole...")
            
            # Convertir l'audio en texte
            try:
                text = self.recognizer.recognize_google(audio, language='fr-FR')
                print(f"🗣️ Texte reconnu: '{text}'")
                return text.lower()
            except sr.UnknownValueError:
                print("❌ Impossible de comprendre l'audio")
                return None
            except sr.RequestError as e:
                print(f"❌ Erreur du service de reconnaissance: {e}")
                return None
                
        except queue.Empty:
            return None
    
    def listen_once(self):
        """Écoute une seule fois et retourne le texte"""
        print("🎤 Écoute en cours... Parlez maintenant")
        
        try:
            with self.microphone as source:
                # Écouter l'audio
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
            
            print("🔄 Traitement de la parole...")
            
            # Convertir en texte
            text = self.recognizer.recognize_google(audio, language='fr-FR')
            print(f"🗣️ Texte reconnu: '{text}'")
            return text.lower()
            
        except sr.WaitTimeoutError:
            print("⏱️ Timeout - aucune parole détectée")
            return None
        except sr.UnknownValueError:
            print("❌ Impossible de comprendre l'audio")
            return None
        except sr.RequestError as e:
            print(f"❌ Erreur du service de reconnaissance: {e}")
            return None
