"""
Script de lancement pour l'interface graphique de l'agent NLU
"""
import sys
import os

# Ajouter le répertoire courant au path pour les imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from project import NLUAgent

def main():
    """Point d'entrée principal pour l'interface graphique"""
    print(" Initialisation de l'agent ")
    
    try:
        # Créer l'agent NLU
        agent = NLUAgent()
        
        # Lancer directement l'interface graphique
        agent.launch_gui()
        
    except KeyboardInterrupt:
        print("\n Application interrompue")
    except Exception as e:
        print(f"❌ Erreur fatale: {e}")
        input("Appuyez sur Entrée pour quitter...")

if __name__ == "__main__":
    main()
