import sys
from PySide6.QtWidgets import (
    QApplication, QWidget, QPushButton,
    QVBoxLayout, QHBoxLayout, QStackedWidget,
    QLabel, QMainWindow
)

class MainMenu(QWidget):
    def __init__(self, stacked_widget):
        super().__init__()
        layout = QVBoxLayout()

        label = QLabel("Main Menu")
        layout.addWidget(label)

        # Row of two buttons side by side
        row_layout = QHBoxLayout()

        dyno_button = QPushButton("Dyno Viewer")
        dyno_button.clicked.connect(lambda: stacked_widget.setCurrentIndex(1))
        row_layout.addWidget(dyno_button)

        settings_button = QPushButton("Settings")
        settings_button.clicked.connect(lambda: stacked_widget.setCurrentIndex(2))
        row_layout.addWidget(settings_button)

        layout.addLayout(row_layout)
        self.setLayout(layout)

class DynoApp(QWidget):
    def __init__(self, stacked_widget):
        super().__init__()
        layout = QVBoxLayout()

        label = QLabel("Dyno Viewer Screen")
        layout.addWidget(label)

        back_button = QPushButton("Back to Menu")
        back_button.clicked.connect(lambda: stacked_widget.setCurrentIndex(0))
        layout.addWidget(back_button)

        self.setLayout(layout)

class SettingsApp(QWidget):
    def __init__(self, stacked_widget):
        super().__init__()
        layout = QVBoxLayout()

        label = QLabel("Settings Screen")
        layout.addWidget(label)

        back_button = QPushButton("Back to Menu")
        back_button.clicked.connect(lambda: stacked_widget.setCurrentIndex(0))
        layout.addWidget(back_button)

        self.setLayout(layout)

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Single Window Navigation")

        # Stack to hold different screens
        self.stacked_widget = QStackedWidget()

        # Add pages
        self.stacked_widget.addWidget(MainMenu(self.stacked_widget))   # index 0
        self.stacked_widget.addWidget(DynoApp(self.stacked_widget))    # index 1
        self.stacked_widget.addWidget(SettingsApp(self.stacked_widget)) # index 2

        self.setCentralWidget(self.stacked_widget)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())