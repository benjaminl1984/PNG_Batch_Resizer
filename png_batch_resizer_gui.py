#!/usr/bin/env python3
"""
PNG Batch Resizer GUI mit PyQt6
Verkleinert alle PNG-Bilder in einem Ordner mit komfortabler GUI
"""

import sys
import os
from pathlib import Path
from PIL import Image
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QHBoxLayout, 
    QWidget, QPushButton, QLabel, QLineEdit, QSpinBox, 
    QProgressBar, QTextEdit, QFileDialog, QGroupBox,
    QMessageBox, QCheckBox
)
from PyQt6.QtCore import QThread, pyqtSignal, Qt
from PyQt6.QtGui import QFont, QIcon


class ImageResizerWorker(QThread):
    """Worker Thread für die Bildverarbeitung"""
    progress_updated = pyqtSignal(int, int, str)  # current, total, message
    finished = pyqtSignal(int, int)  # processed, errors
    error_occurred = pyqtSignal(str)
    
    def __init__(self, folder_path, scale_factor, prefix="scaled_", keep_originals=True):
        super().__init__()
        self.folder_path = Path(folder_path)
        self.scale_factor = scale_factor
        self.prefix = prefix
        self.keep_originals = keep_originals
        self.is_cancelled = False
    
    def cancel(self):
        self.is_cancelled = True
    
    def run(self):
        try:
            # PNG-Dateien finden
            png_files = list(self.folder_path.glob("*.png")) + list(self.folder_path.glob("*.PNG"))
            
            if not png_files:
                self.error_occurred.emit("Keine PNG-Dateien im ausgewählten Ordner gefunden!")
                return
            
            total_files = len(png_files)
            processed = 0
            errors = 0
            
            for i, png_file in enumerate(png_files):
                if self.is_cancelled:
                    break
                
                try:
                    # Bild öffnen
                    with Image.open(png_file) as img:
                        # Originalgröße
                        original_width, original_height = img.size
                        
                        # Neue Größe berechnen
                        new_width = int(original_width * self.scale_factor)
                        new_height = int(original_height * self.scale_factor)
                        
                        # Bild verkleinern
                        resized_img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                        
                        # Ausgabedateiname erstellen
                        if self.keep_originals:
                            output_name = self.prefix + png_file.name
                        else:
                            output_name = png_file.name
                        
                        output_path = png_file.parent / output_name
                        
                        # Verkleinerte Datei speichern
                        resized_img.save(output_path, "PNG", optimize=True)
                        
                        # Wenn Original nicht behalten werden soll, löschen
                        if not self.keep_originals and output_path != png_file:
                            os.remove(png_file)
                        
                        processed += 1
                        message = f"✓ {png_file.name}: {original_width}x{original_height} → {new_width}x{new_height}"
                        self.progress_updated.emit(i + 1, total_files, message)
                        
                except Exception as e:
                    errors += 1
                    message = f"✗ Fehler bei {png_file.name}: {str(e)}"
                    self.progress_updated.emit(i + 1, total_files, message)
            
            self.finished.emit(processed, errors)
            
        except Exception as e:
            self.error_occurred.emit(f"Unerwarteter Fehler: {str(e)}")


class PNGBatchResizerGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.worker = None
        self.init_ui()
    
    def init_ui(self):
        self.setWindowTitle("PNG Batch Resizer")
        self.setGeometry(100, 100, 600, 500)
        
        # Zentrales Widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Hauptlayout
        layout = QVBoxLayout(central_widget)
        
        # Titel
        title_label = QLabel("PNG Batch Resizer")
        title_font = QFont()
        title_font.setPointSize(16)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)
        
        # Ordner-Auswahl Gruppe
        folder_group = QGroupBox("Ordner auswählen")
        folder_layout = QHBoxLayout(folder_group)
        
        self.folder_path_edit = QLineEdit()
        self.folder_path_edit.setPlaceholderText("Pfad zum Ordner mit PNG-Bildern...")
        folder_layout.addWidget(self.folder_path_edit)
        
        self.browse_button = QPushButton("Durchsuchen")
        self.browse_button.clicked.connect(self.browse_folder)
        folder_layout.addWidget(self.browse_button)
        
        layout.addWidget(folder_group)
        
        # Einstellungen Gruppe
        settings_group = QGroupBox("Einstellungen")
        settings_layout = QVBoxLayout(settings_group)
        
        # Skalierung
        scale_layout = QHBoxLayout()
        scale_layout.addWidget(QLabel("Neue Größe (%):"))
        
        self.scale_spinbox = QSpinBox()
        self.scale_spinbox.setRange(1, 100)
        self.scale_spinbox.setValue(25)
        self.scale_spinbox.setSuffix("%")
        scale_layout.addWidget(self.scale_spinbox)
        
        scale_layout.addStretch()
        settings_layout.addLayout(scale_layout)
        
        # Präfix
        prefix_layout = QHBoxLayout()
        prefix_layout.addWidget(QLabel("Präfix für neue Dateien:"))
        
        self.prefix_edit = QLineEdit("scaled_")
        prefix_layout.addWidget(self.prefix_edit)
        
        prefix_layout.addStretch()
        settings_layout.addLayout(prefix_layout)
        
        # Originale behalten Checkbox
        self.keep_originals_checkbox = QCheckBox("Originaldateien behalten")
        self.keep_originals_checkbox.setChecked(True)
        settings_layout.addWidget(self.keep_originals_checkbox)
        
        layout.addWidget(settings_group)
        
        # Buttons
        button_layout = QHBoxLayout()
        
        self.start_button = QPushButton("Verarbeitung starten")
        self.start_button.clicked.connect(self.start_processing)
        self.start_button.setStyleSheet("QPushButton { background-color: #4CAF50; color: white; font-weight: bold; padding: 8px; }")
        button_layout.addWidget(self.start_button)
        
        self.cancel_button = QPushButton("Abbrechen")
        self.cancel_button.clicked.connect(self.cancel_processing)
        self.cancel_button.setEnabled(False)
        self.cancel_button.setStyleSheet("QPushButton { background-color: #f44336; color: white; font-weight: bold; padding: 8px; }")
        button_layout.addWidget(self.cancel_button)
        
        layout.addLayout(button_layout)
        
        # Fortschrittsbalken
        self.progress_bar = QProgressBar()
        layout.addWidget(self.progress_bar)
        
        # Status-Label
        self.status_label = QLabel("Bereit")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status_label)
        
        # Log-Ausgabe
        log_group = QGroupBox("Verarbeitungslog")
        log_layout = QVBoxLayout(log_group)
        
        self.log_text = QTextEdit()
        self.log_text.setMaximumHeight(150)
        self.log_text.setReadOnly(True)
        log_layout.addWidget(self.log_text)
        
        # Log löschen Button
        clear_log_button = QPushButton("Log löschen")
        clear_log_button.clicked.connect(self.log_text.clear)
        log_layout.addWidget(clear_log_button)
        
        layout.addWidget(log_group)
    
    def browse_folder(self):
        """Ordner-Dialog öffnen"""
        folder = QFileDialog.getExistingDirectory(self, "Ordner mit PNG-Bildern auswählen")
        if folder:
            self.folder_path_edit.setText(folder)
    
    def start_processing(self):
        """Bildverarbeitung starten"""
        folder_path = self.folder_path_edit.text().strip()
        
        if not folder_path:
            QMessageBox.warning(self, "Fehler", "Bitte wählen Sie einen Ordner aus!")
            return
        
        if not os.path.exists(folder_path):
            QMessageBox.warning(self, "Fehler", "Der ausgewählte Ordner existiert nicht!")
            return
        
        # UI für Verarbeitung vorbereiten
        self.start_button.setEnabled(False)
        self.cancel_button.setEnabled(True)
        self.progress_bar.setValue(0)
        self.status_label.setText("Verarbeitung läuft...")
        
        # Log-Eintrag
        scale_percent = self.scale_spinbox.value()
        prefix = self.prefix_edit.text()
        keep_originals = self.keep_originals_checkbox.isChecked()
        
        self.log_text.append(f"=== Neue Verarbeitung gestartet ===")
        self.log_text.append(f"Ordner: {folder_path}")
        self.log_text.append(f"Skalierung: {scale_percent}%")
        self.log_text.append(f"Präfix: '{prefix}'")
        self.log_text.append(f"Originale behalten: {'Ja' if keep_originals else 'Nein'}")
        self.log_text.append("-" * 40)
        
        # Worker Thread starten
        scale_factor = scale_percent / 100
        self.worker = ImageResizerWorker(folder_path, scale_factor, prefix, keep_originals)
        self.worker.progress_updated.connect(self.update_progress)
        self.worker.finished.connect(self.processing_finished)
        self.worker.error_occurred.connect(self.processing_error)
        self.worker.start()
    
    def cancel_processing(self):
        """Verarbeitung abbrechen"""
        if self.worker:
            self.worker.cancel()
            self.status_label.setText("Abbruch wird verarbeitet...")
    
    def update_progress(self, current, total, message):
        """Fortschritt aktualisieren"""
        self.progress_bar.setMaximum(total)
        self.progress_bar.setValue(current)
        self.status_label.setText(f"Verarbeitet: {current}/{total}")
        self.log_text.append(message)
        
        # Automatisch zum Ende scrollen
        self.log_text.verticalScrollBar().setValue(
            self.log_text.verticalScrollBar().maximum()
        )
    
    def processing_finished(self, processed, errors):
        """Verarbeitung abgeschlossen"""
        self.start_button.setEnabled(True)
        self.cancel_button.setEnabled(False)
        
        self.log_text.append("-" * 40)
        self.log_text.append(f"✓ Verarbeitung abgeschlossen!")
        self.log_text.append(f"Erfolgreich verarbeitet: {processed} Dateien")
        if errors > 0:
            self.log_text.append(f"Fehler: {errors} Dateien")
            self.status_label.setText(f"Abgeschlossen mit {errors} Fehlern")
        else:
            self.status_label.setText("Erfolgreich abgeschlossen!")
        
        # Erfolgs-Dialog
        if errors == 0:
            QMessageBox.information(self, "Erfolg", f"Alle {processed} PNG-Dateien wurden erfolgreich verarbeitet!")
        else:
            QMessageBox.warning(self, "Teilweise erfolgreich", 
                               f"{processed} Dateien verarbeitet, {errors} Fehler aufgetreten.")
    
    def processing_error(self, error_message):
        """Fehler bei der Verarbeitung"""
        self.start_button.setEnabled(True)
        self.cancel_button.setEnabled(False)
        self.status_label.setText("Fehler aufgetreten")
        self.log_text.append(f"FEHLER: {error_message}")
        
        QMessageBox.critical(self, "Fehler", error_message)


def main():
    app = QApplication(sys.argv)
    
    # Anwendungsinformationen
    app.setApplicationName("PNG Batch Resizer")
    app.setApplicationVersion("1.0")
    
    # Hauptfenster erstellen und anzeigen
    window = PNGBatchResizerGUI()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()