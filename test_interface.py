"""
Script de test pour l'interface NLU
"""
import sys
import os

# Test des imports
def test_imports():
    print("🔍 Test des imports...")
    
    try:
        from project import NLUAgent
        print("✅ Import de NLUAgent réussi")
    except Exception as e:
        print(f"❌ Erreur import NLUAgent: {e}")
        return False
    
    try:
        from gui_interface import run_gui_app
        print("✅ Import de l'interface GUI réussi")
    except Exception as e:
        print(f"❌ Erreur import GUI: {e}")
        print("💡 Installez PyQt5: pip install PyQt5")
        return False
    
    try:
        from actions import ACTIONS, AVAILABLE_INTENTS
        print(f"✅ Actions chargées: {len(ACTIONS)} actions disponibles")
        for intent in AVAILABLE_INTENTS:
            print(f"   - {intent}")
    except Exception as e:
        print(f"❌ Erreur import actions: {e}")
        return False
    
    return True

def test_nlu_agent():
    print("\n🤖 Test de l'agent NLU...")
    
    try:
        from project import NLUAgent
        agent = NLUAgent()
        print("✅ Agent NLU créé avec succès")
        
        # Test de détection d'intention
        test_phrases = [
            "allume la lumière",
            "lance ma musique",
            "réveil à 7h"
        ]
        
        for phrase in test_phrases:
            try:
                print(f"\n🔍 Test: '{phrase}'")
                intent, confidence = agent.detect_intent_classifier(phrase)
                print(f"   🎯 Résultat: {intent} (confiance: {confidence:.3f})")
            except Exception as e:
                print(f"   ❌ Erreur: {e}")
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur création agent: {e}")
        return False

def main():
    print("🧪 Tests de l'interface NLU")
    print("=" * 40)
    
    # Test des imports
    if not test_imports():
        print("\n❌ Échec des tests d'import")
        return
    
    # Test de l'agent NLU
    if not test_nlu_agent():
        print("\n❌ Échec des tests de l'agent")
        return
    
    print("\n✅ Tous les tests sont passés !")
    print("\n🚀 Vous pouvez maintenant lancer:")
    print("   - python project.py (mode terminal)")
    print("   - python run_gui.py (mode graphique)")
    print("   - python project.py --gui (mode graphique)")

if __name__ == "__main__":
    main()
