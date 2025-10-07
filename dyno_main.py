import sys
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QPushButton, QLabel, QMessageBox
)
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt, QSize

# Import ConductNewTest
try:
    from conduct_new_test import ConductNewTest
except ImportError:
    # Fallback/Mock for the New Test tool if the file is missing
    class ConductNewTest(QWidget):
        def __init__(self, switch_callback):
            super().__init__()
            self.switch_callback = switch_callback
            layout = QVBoxLayout(self)
            layout.addWidget(QLabel("Conduct New Test Tool Mockup"))
            btn_back = QPushButton("Back to Menu (Mock)")
            btn_back.clicked.connect(self.switch_callback)
            layout.addWidget(btn_back)

# Import Demo Run
try:
    from demo_run import DemoRun
except ImportError:
    # Fallback/Mock for the New Test tool if the file is missing
    class ConductNewTest(QWidget):
        def __init__(self, switch_callback):
            super().__init__()
            self.switch_callback = switch_callback
            layout = QVBoxLayout(self)
            layout.addWidget(QLabel("Conduct New Test Tool Mockup"))
            btn_back = QPushButton("Back to Menu (Mock)")
            btn_back.clicked.connect(self.switch_callback)
            layout.addWidget(btn_back)


# --- Widget for the Main Menu View ---

class MainMenuWidget(QWidget):
    """Encapsulates the UI elements for the main navigation screen."""

    def __init__(self, app_instance, parent=None):
        super().__init__(parent)
        self.app_instance = app_instance

        main_layout = QVBoxLayout(self)
        main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Title Label
        title_label = QLabel("Shock Dyno App Navigation Console")
        title_label.setObjectName("TitleLabel")
        font = QFont("Helvetica", 18)
        font.setBold(True)
        title_label.setFont(font)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title_label)

        # --- Navigation Buttons ---

        # 1. Run Shock Dyno Test Button
        btn_run = QPushButton("1. Run Shock Dyno Test")
        btn_run.clicked.connect(self.app_instance.run_test)
        main_layout.addWidget(btn_run)

        # 2. Analyze Previous Test Data Button (Placeholder)
        btn_analyze = QPushButton("2. Analyze Previous Test Data")
        btn_analyze.clicked.connect(self.app_instance.analyze_data)
        main_layout.addWidget(btn_analyze)

        # 3. Free Run Dyno Button
        btn_free = QPushButton("3. Free Run Dyno (Manual Control)")
        btn_free.clicked.connect(self.app_instance.free_run)
        main_layout.addWidget(btn_free)

        # 4. Trial run without hardware
        btn_free = QPushButton("4. Demo Run Without Hardware")
        btn_free.clicked.connect(self.app_instance.demo_run)
        main_layout.addWidget(btn_free)

        main_layout.addStretch()


# --- Main Application Class (QMainWindow) ---

class ShockDynoApp(QMainWindow):
    """
    Main application window for the Shock Dyno suite, built with PySide6.
    Handles view swapping and tool instantiation.
    """

    def __init__(self):
        super().__init__()

        self.setWindowTitle("Shock Dyno Application Suite")
        self.setFixedSize(QSize(600, 400))

        # Common CSS style
        self.setStyleSheet("""
            QWidget { background-color: #f0f0f0; }
            QLabel#TitleLabel { color: #333; margin-bottom: 20px; }
            QPushButton {
                background-color: #4CAF50; color: white; padding: 15px 30px; 
                border-radius: 8px; font-size: 14pt; font-weight: bold;
                min-width: 250px; margin-bottom: 10px; border: none;
            }
            QPushButton:hover { background-color: #45a049; }
            QPushButton:pressed { background-color: #38761d; }
            /* Styling for tool back buttons */
            QPushButton#BackBtn {
                background-color: #888; 
                min-width: 100px;
                padding: 5px 15px;
                font-size: 10pt;
            }
            QPushButton#BackBtn:hover { background-color: #777; }
            /* Status label styling */
            QLabel#StatusLabel {
                font-weight: bold;
                padding: 5px;
                margin: 10px 0;
                border-radius: 4px;
                background-color: #eee;
                text-align: center;
            }
        """)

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
            self.setFixedSize(QSize(900, 700))
        else:
            self.setFixedSize(QSize(600, 400))

    def show_main_menu(self):
        """Displays the main menu screen."""
        menu_widget = MainMenuWidget(self)
        self.switch_widget(menu_widget)

    # --- Tool Navigation Methods ---

    def run_test(self):
        """Navigates to Tool 1: Run Shock Dyno Test (ConductNewTest)."""
        conduct_new_test_tool = ConductNewTest(switch_callback=self.show_main_menu)
        self.switch_widget(conduct_new_test_tool)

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
        """Navigates to Tool 1: Run Shock Dyno Test (ConductNewTest)."""
        demo_test_tool = ConductNewTest(switch_callback=self.show_main_menu)
        self.switch_widget(demo_test_tool)


# --- Execution ---

if __name__ == "__main__":
    app = QApplication(sys.argv)
    main_window = ShockDynoApp()
    main_window.show()
    sys.exit(app.exec())
