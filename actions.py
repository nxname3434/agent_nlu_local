"""
Fichier d'actions personnalisables par l'utilisateur.
Chaque action correspond à une intention et contient le code à exécuter.
"""

# Dictionnaire des actions disponibles
ACTIONS = {
    "jouer musique": {
        "description": "Lance la lecture de musique",
        "code": """

import os
import subprocess

def execute():
    try:
        # Exemple : ouvrir Spotify ou un lecteur par défaut
        subprocess.run(['start', 'spotify:'], shell=True, check=True)
        print("🎵 Musique lancée !")
    except Exception as e:
        print(f"❌ Erreur lors du lancement de la musique: {e}")

"""
    },
    
    "allumer lumière": {
        "description": "Contrôle l'éclairage",
        "code": """

import requests

def execute():
    try:
        # Exemple : API pour contrôler des ampoules connectées
        # response = requests.post('http://192.168.1.100/api/lights/on')
        print("💡 Lumière allumée !")
        # Simuler l'action
        print("🔆 Éclairage activé dans le salon")
    except Exception as e:
        print(f"❌ Erreur lors de l'allumage: {e}")

"""
    },
    
    "mettre réveil": {
        "description": "Programme un réveil",
        "code": """

import datetime
import os

def execute():
    try:
        # Exemple : programmer un réveil système
        print("⏰ Réveil programmé !")
        now = datetime.datetime.now()
        wake_time = now + datetime.timedelta(hours=8)
        print(f"🌅 Réveil prévu pour {wake_time.strftime('%H:%M')}")
        
        # Ici vous pourriez ajouter la logique pour programmer réellement le réveil
        # Par exemple, créer une tâche planifiée Windows
    except Exception as e:
        print(f"❌ Erreur lors de la programmation du réveil: {e}")

"""
    },
    
    "executer une action": {
        "description": "execute une action",
        "code": """
def execute():
    print("coucou")
"""
    },
    
}

# Liste des intentions disponibles (utilisée par le système de classification)
AVAILABLE_INTENTS = ['jouer musique', 'allumer lumière', 'mettre réveil', 'executer une action']
