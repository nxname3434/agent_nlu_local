import importlib.util
import sys
import os
from typing import Dict, Any

class ActionManager:
    def __init__(self):
        self.compiled_actions = {}
        # Import initial actions
        self._load_initial_actions()
        print("🔧 ActionManager initialisé (compilation à la demande)")
    
    def _load_initial_actions(self):
        """Charge les actions initiales"""
        try:
            import actions
            self.actions_dict = actions.ACTIONS.copy()
            self.available_intents = actions.AVAILABLE_INTENTS.copy()
        except ImportError:
            self.actions_dict = {}
            self.available_intents = []
    
    def _compile_action_on_demand(self, intent: str):
        """Compile une action spécifique à la demande"""
        if intent in self.compiled_actions:
            return True  # Déjà compilée
            
        if intent not in self.actions_dict:
            print(f"❌ Action '{intent}' non définie")
            return False
            
        try:
            action_data = self.actions_dict[intent]
            print(f"🔄 Compilation de l'action '{intent}'...")
            
            # Créer un module dynamique pour l'action
            module_name = f"action_{intent.replace(' ', '_').replace('-', '_')}"
            spec = importlib.util.spec_from_loader(module_name, loader=None)
            module = importlib.util.module_from_spec(spec)
            
            # Exécuter le code de l'action dans le contexte du module
            exec(action_data["code"], module.__dict__)
            
            # Stocker la fonction execute
            if hasattr(module, 'execute'):
                self.compiled_actions[intent] = module.execute
                print(f"✅ Action '{intent}' compilée avec succès")
                return True
            else:
                print(f"❌ L'action '{intent}' doit définir une fonction 'execute()'")
                return False
                
        except Exception as e:
            print(f"❌ Erreur compilation '{intent}': {e}")
            return False
    
    def add_new_action(self, name: str, description: str, code: str):
        """Ajoute une nouvelle action et la sauvegarde dans actions.py"""
        # Valider le code
        if not code.strip():
            raise ValueError("Le code ne peut pas être vide")
        
        if "def execute():" not in code:
            # Ajouter automatiquement la fonction execute si elle n'existe pas
            indented_code = '\n'.join(['    ' + line for line in code.split('\n')])
            code = f"def execute():\n{indented_code}"
        
        # Tester la compilation du code
        try:
            compile(code, '<string>', 'exec')
        except SyntaxError as e:
            raise ValueError(f"Erreur de syntaxe dans le code: {e}")
        
        # Ajouter l'action au dictionnaire local
        self.actions_dict[name] = {
            "description": description,
            "code": code
        }
        
        # Ajouter à la liste des intentions
        if name not in self.available_intents:
            self.available_intents.append(name)
        
        # Sauvegarder dans le fichier actions.py
        self._save_actions_to_file()
        
        print(f"✅ Action '{name}' ajoutée et sauvegardée")
        return True
    
    def _save_actions_to_file(self):
        """Sauvegarde toutes les actions dans le fichier actions.py"""
        try:
            actions_content = '''"""
Fichier d'actions personnalisables par l'utilisateur.
Chaque action correspond à une intention et contient le code à exécuter.
"""

# Dictionnaire des actions disponibles
ACTIONS = {
'''
            
            for intent, action_data in self.actions_dict.items():
                # Échapper les guillemets dans le code
                escaped_code = action_data["code"].replace('"""', '\\"\\"\\"')
                
                actions_content += f'''    "{intent}": {{
        "description": "{action_data['description']}",
        "code": """{action_data['code']}"""
    }},
    
'''
            
            actions_content += '''}

# Liste des intentions disponibles (utilisée par le système de classification)
AVAILABLE_INTENTS = ''' + str(self.available_intents) + '''
'''
            
            # Écrire dans le fichier
            with open("actions.py", "w", encoding="utf-8") as f:
                f.write(actions_content)
                
            print("💾 Fichier actions.py mis à jour")
            
        except Exception as e:
            print(f"❌ Erreur lors de la sauvegarde: {e}")
            raise
    
    def execute_action(self, intent: str, confidence: float = 0.0):
        """Exécute l'action correspondant à l'intention détectée"""
        # Compiler l'action si nécessaire
        if not self._compile_action_on_demand(intent):
            return False
        
        print(f"🚀 Exécution de l'action: {intent} (confiance: {confidence:.3f})")
        print(f"📝 Description: {self.actions_dict[intent]['description']}")
        
        try:
            # Exécuter l'action compilée
            self.compiled_actions[intent]()
            print(f"✅ Action '{intent}' exécutée avec succès")
            return True
        except Exception as e:
            print(f"❌ Erreur lors de l'exécution de '{intent}': {e}")
            return False
    
    def get_available_intents(self):
        """Retourne la liste des intentions disponibles"""
        return self.available_intents
    
    def precompile_action(self, intent: str):
        """Permet de précompiler une action spécifique si souhaité"""
        return self._compile_action_on_demand(intent)
    
    def precompile_all_actions(self):
        """Précompile toutes les actions (optionnel, pour optimiser)"""
        print("🔧 Précompilation de toutes les actions...")
        success_count = 0
        
        for intent in self.available_intents:
            if self._compile_action_on_demand(intent):
                success_count += 1
        
        print(f"✅ {success_count}/{len(self.available_intents)} actions précompilées")
    
    def reload_actions(self):
        """Recharge et recompile toutes les actions"""
        print("🔄 Rechargement des actions...")
        
        try:
            # Recharger le module actions
            import actions
            importlib.reload(actions)
            
            # Mettre à jour les dictionnaires locaux
            self.actions_dict = actions.ACTIONS.copy()
            self.available_intents = actions.AVAILABLE_INTENTS.copy()
            
            # Vider le cache de compilation
            self.compiled_actions.clear()
            
            print("✅ Actions rechargées - recompilation à la prochaine utilisation")
            return True
        except Exception as e:
            print(f"❌ Erreur lors du rechargement: {e}")
            return False
    
    def get_compilation_status(self):
        """Affiche le statut de compilation des actions"""
        print(f"📊 Actions compilées: {len(self.compiled_actions)}/{len(self.available_intents)}")
        for intent in self.available_intents:
            status = "✅ Compilée" if intent in self.compiled_actions else "⏳ Non compilée"
            print(f"  - {intent}: {status}")
