

from __future__ import annotations
import sys
from PySide6.QtWidgets import (QApplication, QWidget, QComboBox, QDialog,
                               QDialogButtonBox, QGridLayout, QGroupBox,
                               QFormLayout, QHBoxLayout, QLabel, QLineEdit,
                               QMenu, QMenuBar, QPushButton, QSpinBox,
                               QTextEdit, QVBoxLayout, QMainWindow, QSizePolicy)
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt, QSize
from conduct_new_test import ConductNewTest
from demo_run import DemoRun

# --- Widget for the Main Menu View ---

class MainMenu(QDialog):
    """Encapsulates the UI elements for the main navigation screen."""

    def __init__(self, app_instance, parent=None):

        super().__init__(parent)
        self.app_instance = app_instance

        self.create_main_options()

        main_layout = QVBoxLayout()
        main_layout.addWidget(self.main_options)
        # main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setLayout(main_layout)
        self.setWindowTitle("Shock Dyno App")

    def create_main_options(self):

        self.main_options = QGroupBox("Navigation Options")
        layout = QVBoxLayout()

        # add navigation buttons
        btn_run = QPushButton("1. Run Shock Dyno Test")
        btn_run.clicked.connect(self.app_instance.run_test)
        layout.addWidget(btn_run)

        btn_analyze = QPushButton("2. Analyze Previous Test Data")
        btn_analyze.clicked.connect(self.app_instance.analyze_data)
        layout.addWidget(btn_analyze)

        btn_free = QPushButton("3. Free Run Dyno (Manual Control)")
        btn_free.clicked.connect(self.app_instance.free_run)
        layout.addWidget(btn_free)

        btn_demo = QPushButton("4. Demo Run (No Hardware Required To Run))")
        btn_demo.clicked.connect(self.app_instance.demo_run)
        layout.addWidget(btn_demo)

        self.main_options.setLayout(layout)

class ShockDynoApp(QMainWindow):
    """
    Main application window for the Shock Dyno suite, built with PySide6.
    Handles view swapping and tool instantiation.
    """

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Shock Dyno Application Suite")
        self.resize(QSize(900, 700))
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.show_main_menu()

    def switch_widget(self, new_widget: QWidget):
        """Swaps the current central widget with the new tool/widget."""
        old_widget = self.centralWidget()
        self.setCentralWidget(new_widget)
        if old_widget:
            # Delete the old widget to free up resources
            old_widget.deleteLater()

        # Adjust size for the new widget if necessary
        if isinstance(new_widget, ConductNewTest):
            self.resize(QSize(900, 700))
        elif isinstance(new_widget, DemoRun):
            self.resize(QSize(900, 700))
        else:
            self.resize(QSize(600, 400))

    def show_main_menu(self):
        """Displays the main menu screen."""
        menu_widget = MainMenu(self)
        self.switch_widget(menu_widget)

    # --- Tool Navigation Methods ---

    def run_test(self):
        widget = ConductNewTest(switch_callback=self.show_main_menu)
        self.switch_widget(widget)

    def analyze_data(self):
        """Placeholder for Tool 2: Analyze Previous Test Data."""
        QMessageBox.information(self, "Tool 2",
                                "Placeholder: The Analysis Tool is currently disabled. Please re-enable it to proceed.",
                                QMessageBox.StandardButton.Ok)

    def free_run(self):
        """Placeholder method for Tool 3."""
        QMessageBox.information(self, "Tool 3", "Placeholder: Entering Free Run/Manual Control Mode...",
                                QMessageBox.StandardButton.Ok)

    def demo_run(self):
        widget = DemoRun(switch_callback=self.show_main_menu)
        self.switch_widget(widget)


# --- Execution ---

if __name__ == "__main__":
    app = QApplication(sys.argv)
    main_window = ShockDynoApp()
    main_window.show()
    sys.exit(app.exec())











