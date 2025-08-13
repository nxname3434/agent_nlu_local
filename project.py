import threading
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import time
import torch
import torch.optim as optim
from utils import model, IntentClassifier
from cache import EmbeddingCache
from action_manager import ActionManager
from voice_interface import VoiceInterface

sentences=["allume la lumière", "je dois me réveiller"]

class NLUAgent:
    def __init__(self):
        # Initialiser les composants
        self.embedding_cache = EmbeddingCache()
        self.action_manager = ActionManager()
        self.voice_interface = VoiceInterface()
        
        # Configuration
        self.confidence_threshold = 0.5
        self.use_classifier = True  # True pour classification, False pour recherche vectorielle
        
        # Initialiser le modèle de classification
        self._init_classifier()
        
        print(" Agent NLU initialisé avec succès")
    
    def _init_classifier(self):
        """Initialise le modèle de classification"""
        original_intents = self.action_manager.get_available_intents()
        embedding_dim = 384
        num_classes = len(original_intents)
        
        self.classifier_model = IntentClassifier(embedding_dim, num_classes)
        self.original_intents = original_intents
        
        model_path = "intent_classifier.pth"
        
        # Charger ou entraîner le modèle
        try:
            # Vérifier la compatibilité du modèle sauvegardé
            saved_state = torch.load(model_path)
            
            # Vérifier les dimensions du modèle sauvegardé
            saved_weight_shape = saved_state['linear.weight'].shape
            current_weight_shape = self.classifier_model.linear.weight.shape
            
            if saved_weight_shape != current_weight_shape:
                print(f"⚠️ Incompatibilité détectée:")
                print(f"   Modèle sauvegardé: {saved_weight_shape[0]} classes")
                print(f"   Modèle actuel: {current_weight_shape[0]} classes")
                print("🔄 Réentraînement nécessaire...")
                raise ValueError("Model size mismatch")
            
            self.classifier_model.load_state_dict(saved_state)
            print(" Modèle de classification chargé")
            
        except (FileNotFoundError, ValueError, RuntimeError) as e:
            if isinstance(e, ValueError) and "mismatch" in str(e):
                print("🔄 Réentraînement dû au changement du nombre d'intentions...")
            else:
                print("🔄 Entraînement initial du modèle de classification...")
            self._train_classifier(model_path)
    def _train_classifier(self, model_path):
        """Entraîne le modèle de classification"""
        # Obtenir toutes les actions disponibles
        all_intents = self.action_manager.get_available_intents()
        
        # Données d'entraînement basiques pour les actions existantes
        base_training_data = {
            "jouer musique": ["lance ma musique", "met de la musique", "joue une chanson", "musique", "son"],
            "allumer lumière": ["allume la lumière", "éclaire la pièce", "j'ai besoin de lumière", "lumière", "éclairage"],
            "mettre réveil": ["réveil à 7h", "programme un réveil", "réveille-moi demain", "réveil", "alarme"],
            "executer une action": ["fais quelque chose", "exécute", "lance", "action", "commande"]
        }
        
        training_sentences = []
        training_labels = []
        
        # Ajouter les données d'entraînement pour chaque intention
        for i, intent in enumerate(all_intents):
            if intent in base_training_data:
                # Utiliser les données prédéfinies
                sentences = base_training_data[intent]
            else:
                # Générer des phrases basiques pour les nouvelles actions
                sentences = [
                    intent,
                    intent.replace("_", " "),
                    f"lance {intent}",
                    f"exécute {intent}",
                    f"fais {intent}"
                ]
            
            for sentence in sentences:
                training_sentences.append(sentence)
                training_labels.append(i)
        
        if not training_sentences:
            print(" Aucune donnée d'entraînement disponible")
            return
        
        print(f"🔄 Entraînement avec {len(training_sentences)} exemples pour {len(all_intents)} intentions")
        
        # Obtenir les embeddings
        training_embeddings = self.get_embeddings_with_cache(training_sentences)
        
        # Configuration d'entraînement
        optimizer = torch.optim.Adam(self.classifier_model.parameters(), lr=0.001)
        criterion = torch.nn.CrossEntropyLoss()
        
        X_train = torch.FloatTensor(training_embeddings)
        y_train = torch.LongTensor(training_labels)
        
        # Entraînement
        self.classifier_model.train()
        for epoch in range(100):
            optimizer.zero_grad()
            outputs = self.classifier_model(X_train)
            loss = criterion(outputs, y_train)
            loss.backward()
            optimizer.step()
            
            if epoch % 20 == 0:
                print(f"Époque {epoch}, Loss: {loss.item():.4f}")
        
        torch.save(self.classifier_model.state_dict(), model_path)
        print("✅ Modèle entraîné et sauvegardé")
    
    def get_embeddings_with_cache(self, sentences):
        """Get embeddings with caching layer"""
        embeddings = []
        sentences_to_compute = []
        indices_to_compute = []
        
        # Check cache first
        for i, sentence in enumerate(sentences):
            if self.embedding_cache.contains(sentence):
                cached_embedding = self.embedding_cache.get(sentence)
                embeddings.append(cached_embedding)
                print(f"✅ Cache hit: {sentence[:30]}...")
            else:
                embeddings.append(None)  # placeholder
                sentences_to_compute.append(sentence)
                indices_to_compute.append(i)
                print(f" Cache miss: {sentence[:30]}...")
        
        # Compute missing embeddings in batch
        if sentences_to_compute:
            print(f"🔄 Calcul de {len(sentences_to_compute)} embeddings...")
            new_embeddings = model.encode(sentences_to_compute)
            
            # Store in cache and update results
            for j, idx in enumerate(indices_to_compute):
                embedding = new_embeddings[j]
                sentence = sentences_to_compute[j]
                self.embedding_cache.set(sentence, embedding)
                embeddings[idx] = embedding
        
        return np.array(embeddings)
    
    def detect_intent_classifier(self, text):
        """Détecte l'intention avec le modèle de classification"""
        embedding = self.get_embeddings_with_cache([text])
        
        self.classifier_model.eval()
        with torch.no_grad():
            test_embedding = torch.FloatTensor(embedding)
            predictions = self.classifier_model(test_embedding)
            predicted_label = torch.argmax(predictions, dim=1)[0]
            confidence = predictions[0][predicted_label].item()
            
            intent = self.original_intents[predicted_label.item()]
            return intent, confidence
    
    def detect_intent_vector_search(self, text):
        """Détecte l'intention avec la recherche vectorielle"""
        embedding_phrase = self.get_embeddings_with_cache([text])
        embedding_intents = self.get_embeddings_with_cache(self.original_intents)
        
        similarities = cosine_similarity(embedding_phrase, embedding_intents)[0]
        best_match_idx = np.argmax(similarities)
        intent = self.original_intents[best_match_idx]
        confidence = similarities[best_match_idx]
        
        return intent, confidence
    
    def process_command(self, text):
        """Traite une commande textuelle"""
        if not text:
            return False
        
        print(f"🔍 Analyse de: '{text}'")
        
        # Détecter l'intention
        if self.use_classifier:
            intent, confidence = self.detect_intent_classifier(text)
            method = "Classification"
        else:
            intent, confidence = self.detect_intent_vector_search(text)
            method = "Recherche vectorielle"
        
        print(f"🎯 Intention détectée: {intent} ({method}, confiance: {confidence:.3f})")
        
        # Vérifier le seuil de confiance
        if confidence < self.confidence_threshold:
            print(f"⚠️ Confiance trop faible ({confidence:.3f} < {self.confidence_threshold})")
            print("💡 Essayez de reformuler votre demande")
            return False
        
        # Exécuter l'action
        return self.action_manager.execute_action(intent, confidence)
    
    def start_voice_mode(self):
        """Démarre le mode vocal continu"""
        print("🎤 Mode vocal activé - Parlez pour donner des commandes")
        print("💬 Dites 'arrêter' pour quitter")
        
        self.voice_interface.start_listening()
        
        try:
            while True:
                # Obtenir le texte de la reconnaissance vocale
                text = self.voice_interface.get_speech_text(timeout=1)
                
                if text:
                    # Commande d'arrêt
                    if "arrêter" in text or "stop" in text or "quitter" in text:
                        print("👋 Arrêt du mode vocal")
                        break
                    
                    # Traiter la commande
                    self.process_command(text)
                    print("\n💬 En attente de la prochaine commande...")
                
                time.sleep(0.1)
                
        except KeyboardInterrupt:
            print("\n👋 Mode vocal interrompu")
        finally:
            self.voice_interface.stop_listening()
    
    def interactive_mode(self):
        """Mode interactif texte"""
        print("💬 Mode interactif - Tapez vos commandes")
        print("💡 Tapez 'voice' pour passer en mode vocal")
        print("💡 Tapez 'gui' pour lancer l'interface graphique")
        print("💡 Tapez 'quit' pour quitter")
        
        while True:
            try:
                command = input("\n🤖 Votre commande: ").strip()
                
                if command.lower() in ['quit', 'exit', 'quitter']:
                    print(" Au revoir !")
                    break
                elif command.lower() == 'voice':
                    self.start_voice_mode()
                elif command.lower() == 'gui':
                    self.launch_gui()
                elif command:
                    self.process_command(command)
                    
            except KeyboardInterrupt:
                print("\n fin de l'interaction")
                break
    
    def launch_gui(self):
        """Lance l'interface graphique"""
        try:
            from gui_interface import run_gui_app
            print(" Lancement de l'interface graphique...")
            run_gui_app(self)
        except ImportError as e:
            print(f" Erreur d'import de l'interface graphique: {e}")
            print(" Assurez-vous que PyQt5 est installé: pip install PyQt5")
        except Exception as e:
            print(f" Erreur lors du lancement de l'interface: {e}")

# Point d'entrée
if __name__ == "__main__":
    import sys
    
    # Créer et lancer l'agent
    agent = NLUAgent()
    
    # Vérifier les arguments de ligne de commande
    if len(sys.argv) > 1 and sys.argv[1] == "--gui":
        # Lancer directement en mode GUI
        agent.launch_gui()
    else:
        # Démarrer en mode interactif terminal
        agent.interactive_mode()
