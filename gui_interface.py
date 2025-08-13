"""
Interface graphique Qt pour l'agent NLU
"""
import sys
import threading
import time
from PyQt5.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, 
                             QTextEdit, QLineEdit, QPushButton, QWidget, QLabel,
                             QCheckBox, QSlider, QGroupBox, QSplitter, QDialog,
                             QDialogButtonBox, QMessageBox, QListWidget, QListWidgetItem)
from PyQt5.QtCore import QThread, pyqtSignal, Qt, QTimer
from PyQt5.QtGui import QFont, QTextCursor, QColor

class NewActionDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("➕ Nouvelle Action")
        self.setGeometry(200, 200, 600, 500)
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        # Nom de l'action
        name_layout = QHBoxLayout()
        name_layout.addWidget(QLabel("Nom de l'action:"))
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Ex: ouvrir navigateur")
        name_layout.addWidget(self.name_input)
        layout.addLayout(name_layout)
        
        # Description
        desc_layout = QHBoxLayout()
        desc_layout.addWidget(QLabel("Description:"))
        self.description_input = QLineEdit()
        self.description_input.setPlaceholderText("Ex: Ouvre le navigateur web par défaut")
        desc_layout.addWidget(self.description_input)
        layout.addLayout(desc_layout)
        
        # Code Python
        layout.addWidget(QLabel("Code Python:"))
        self.code_input = QTextEdit()
        self.code_input.setPlaceholderText("""def execute():
    import subprocess
    print(" Ouverture du navigateur...")
    subprocess.run(['start', 'https://www.google.com'], shell=True)
    print(" Navigateur ouvert!")""")
        self.code_input.setFont(QFont("Consolas", 10))
        layout.addWidget(self.code_input)
        
        # Boutons
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        
    def get_action_data(self):
        return {
            'name': self.name_input.text().strip(),
            'description': self.description_input.text().strip(),
            'code': self.code_input.toPlainText().strip()
        }

class NLUGuiInterface(QMainWindow):
    def __init__(self, nlu_agent):
        super().__init__()
        self.nlu_agent = nlu_agent
        self.init_ui()
        
    def init_ui(self):
        """Initialise l'interface utilisateur"""
        self.setWindowTitle(" Agent NLU - Interface Graphique")
        self.setGeometry(100, 100, 800, 600)
        
        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Layout principal
        main_layout = QVBoxLayout(central_widget)
        
        # Titre
        title = QLabel(" Agent NLU - Interface de Commandes")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("color: #2c3e50; margin: 10px;")
        main_layout.addWidget(title)
        
        # Zone de configuration
        config_group = self.create_config_section()
        main_layout.addWidget(config_group)
        
        # Zone de gestion des actions
        actions_group = self.create_actions_section()
        main_layout.addWidget(actions_group)
        
        # Zone de saisie
        input_group = self.create_input_section()
        main_layout.addWidget(input_group)
        
        # Zone de résultats
        results_group = self.create_results_section()
        main_layout.addWidget(results_group)
        
        # Connecter les signaux
        self.setup_connections()
        
        # Style global
        self.setStyleSheet("""
            QMainWindow {
                background-color: #ecf0f1;
            }
            QGroupBox {
                font-weight: bold;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                margin: 5px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
        """)
        
    def create_config_section(self):
        """Crée la section de configuration"""
        config_group = QGroupBox("⚙️ Configuration")
        config_layout = QHBoxLayout(config_group)
        
        # Checkbox pour le mode de détection
        self.classifier_checkbox = QCheckBox("Classification (sinon recherche vectorielle)")
        self.classifier_checkbox.setChecked(self.nlu_agent.use_classifier)
        config_layout.addWidget(self.classifier_checkbox)
        
        # Slider pour le seuil de confiance
        confidence_layout = QVBoxLayout()
        confidence_label = QLabel("Seuil de confiance:")
        self.confidence_slider = QSlider(Qt.Horizontal)
        self.confidence_slider.setMinimum(0)
        self.confidence_slider.setMaximum(100)
        self.confidence_slider.setValue(int(self.nlu_agent.confidence_threshold * 100))
        self.confidence_value_label = QLabel(f"{self.nlu_agent.confidence_threshold:.2f}")
        
        confidence_layout.addWidget(confidence_label)
        confidence_layout.addWidget(self.confidence_slider)
        confidence_layout.addWidget(self.confidence_value_label)
        config_layout.addLayout(confidence_layout)
        
        return config_group
        
    def create_actions_section(self):
        """Crée la section de gestion des actions"""
        actions_group = QGroupBox(" Gestion des Actions")
        actions_layout = QVBoxLayout(actions_group)
        
        # Boutons de gestion
        buttons_layout = QHBoxLayout()
        
        self.new_action_button = QPushButton("➕ Nouvelle Action")
        self.new_action_button.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #229954;
            }
        """)
        buttons_layout.addWidget(self.new_action_button)
        
        self.reload_button = QPushButton("🔄 Recharger Actions")
        self.reload_button.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        """)
        buttons_layout.addWidget(self.reload_button)
        
        buttons_layout.addStretch()
        actions_layout.addLayout(buttons_layout)
        
        # Liste des actions disponibles
        actions_layout.addWidget(QLabel("Actions disponibles:"))
        self.actions_list = QListWidget()
        self.actions_list.setMaximumHeight(120)
        self.update_actions_list()
        actions_layout.addWidget(self.actions_list)
        
        return actions_group
        
    def create_input_section(self):
        """Crée la section de saisie"""
        input_group = QGroupBox("✏️ Saisie de commandes")
        input_layout = QHBoxLayout(input_group)
        
        # Champ de saisie
        self.input_field = QLineEdit()
        self.input_field.setPlaceholderText("Tapez votre commande ici... (Ex: allume la lumière)")
        self.input_field.setFont(QFont("Arial", 11))
        self.input_field.setStyleSheet("""
            QLineEdit {
                padding: 10px;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                font-size: 11px;
            }
            QLineEdit:focus {
                border-color: #3498db;
            }
        """)
        input_layout.addWidget(self.input_field)
        
        # Bouton d'envoi
        self.send_button = QPushButton("📤 Exécuter")
        self.send_button.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 5px;
                font-weight: bold;
                min-width: 100px;
            }
            QPushButton:hover {
                background-color: #229954;
            }
            QPushButton:pressed {
                background-color: #1e8449;
            }
        """)
        input_layout.addWidget(self.send_button)
        
        return input_group
        
    def create_results_section(self):
        """Crée la section d'affichage des résultats"""
        results_group = QGroupBox("📊 Résultats")
        results_layout = QVBoxLayout(results_group)
        
        self.results_display = QTextEdit()
        self.results_display.setReadOnly(True)
        self.results_display.setMaximumHeight(150)
        self.results_display.setFont(QFont("Consolas", 9))
        self.results_display.setStyleSheet("""
            QTextEdit {
                background-color: #2c3e50;
                color: #ecf0f1;
                border: 1px solid #34495e;
                border-radius: 5px;
                padding: 8px;
            }
        """)
        results_layout.addWidget(self.results_display)
        
        return results_group
        
    def setup_connections(self):
        """Configure les connexions des signaux"""
        # Envoyer avec Enter ou bouton
        self.input_field.returnPressed.connect(self.send_command)
        self.send_button.clicked.connect(self.send_command)
        
        # Configuration
        self.classifier_checkbox.stateChanged.connect(self.update_detection_mode)
        self.confidence_slider.valueChanged.connect(self.update_confidence_threshold)
        self.reload_button.clicked.connect(self.reload_actions)
        self.new_action_button.clicked.connect(self.show_new_action_dialog)
        
        # Focus sur le champ de saisie
        self.input_field.setFocus()
        
    def send_command(self):
        """Traite la commande saisie"""
        command = self.input_field.text().strip()
        if not command:
            return
            
        self.add_result_message(f"👤 Commande: {command}")
        
        # Vider le champ de saisie
        self.input_field.clear()
        
        # Traiter la commande dans un thread séparé
        self.process_command_async(command)
        
    def process_command_async(self, command):
        """Traite la commande de manière asynchrone"""
        def process():
            try:
                # Émettre un signal pour indiquer le début du traitement
                QTimer.singleShot(0, lambda: self.add_result_message("🔄 Traitement en cours..."))
                
                # Capturer les prints du système
                import io
                import contextlib
                
                captured_output = io.StringIO()
                with contextlib.redirect_stdout(captured_output):
                    success = self.nlu_agent.process_command(command)
                
                output = captured_output.getvalue()
                
                # Afficher le résultat dans l'interface via un signal sûr
                QTimer.singleShot(0, lambda: self.display_processing_result(output, success))
                
            except Exception as e:
                error_msg = f"❌ Erreur: {str(e)}"
                QTimer.singleShot(0, lambda: self.add_result_message(error_msg))
        
        # Lancer dans un thread
        threading.Thread(target=process, daemon=True).start()
        
    def display_processing_result(self, output, success):
        """Affiche le résultat du traitement"""
        if output:
            for line in output.strip().split('\n'):
                if line.strip():
                    self.add_result_message(line)
        
    def show_new_action_dialog(self):
        """Affiche le dialogue de création d'action"""
        dialog = NewActionDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            action_data = dialog.get_action_data()
            
            if not action_data['name'] or not action_data['code']:
                QMessageBox.warning(self, "Erreur", "Le nom et le code sont obligatoires!")
                return
                
            try:
                # Ajouter l'action
                success = self.nlu_agent.action_manager.add_new_action(
                    action_data['name'],
                    action_data['description'] or "Action personnalisée",
                    action_data['code']
                )
                
                if success:
                    # Réentraîner le classificateur avec les nouvelles actions
                    self.add_result_message("🔄 Réentraînement du modèle...")
                    self.nlu_agent.retrain_classifier()
                    
                    # Mettre à jour l'interface
                    self.update_actions_list()
                    self.add_result_message(f"✅ Action '{action_data['name']}' ajoutée avec succès!")
                    self.add_result_message("✅ Modèle réentraîné avec les nouvelles actions")
                else:
                    self.add_result_message("❌ Échec de l'ajout de l'action")
                
            except Exception as e:
                error_msg = f"Erreur lors de l'ajout de l'action:\n{str(e)}"
                QMessageBox.critical(self, "Erreur", error_msg)
                self.add_result_message(f"❌ {error_msg}")
    
    def update_actions_list(self):
        """Met à jour la liste des actions"""
        self.actions_list.clear()
        for intent in self.nlu_agent.action_manager.get_available_intents():
            item = QListWidgetItem(f"🎯 {intent}")
            self.actions_list.addItem(item)
        
    def update_detection_mode(self):
        """Met à jour le mode de détection"""
        self.nlu_agent.use_classifier = self.classifier_checkbox.isChecked()
        mode = "Classification" if self.nlu_agent.use_classifier else "Recherche vectorielle"
        self.add_result_message(f"⚙️ Mode de détection: {mode}")
        
    def update_confidence_threshold(self):
        """Met à jour le seuil de confiance"""
        value = self.confidence_slider.value() / 100.0
        self.nlu_agent.confidence_threshold = value
        self.confidence_value_label.setText(f"{value:.2f}")
        
    def reload_actions(self):
        """Recharge les actions"""
        self.add_result_message("🔄 Rechargement des actions...")
        try:
            success = self.nlu_agent.action_manager.reload_actions()
            if success:
                # Réentraîner le modèle après rechargement
                self.add_result_message("🔄 Réentraînement du modèle...")
                self.nlu_agent.retrain_classifier()
                
                self.update_actions_list()
                self.add_result_message("✅ Actions rechargées avec succès")
                self.add_result_message("✅ Modèle réentraîné")
            else:
                self.add_result_message("❌ Échec du rechargement des actions")
        except Exception as e:
            self.add_result_message(f"❌ Erreur lors du rechargement: {str(e)}")
        
    def add_result_message(self, message):
        """Ajoute un message dans la zone de résultats"""
        timestamp = time.strftime("%H:%M:%S")
        formatted_message = f"[{timestamp}] {message}"
        
        self.results_display.append(formatted_message)
        
        # Faire défiler vers le bas de manière thread-safe
        self.results_display.moveCursor(self.results_display.textCursor().End)
        self.results_display.ensureCursorVisible()

def run_gui_app(nlu_agent):
    """Lance l'application GUI"""
    app = QApplication(sys.argv)
    
    # Style de l'application
    app.setStyle('Fusion')
    
    # Créer et afficher la fenêtre
    window = NLUGuiInterface(nlu_agent)
    window.show()
    
    return app.exec_()
