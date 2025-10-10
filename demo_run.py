import sys
import time
import numpy as np
import pandas as pd
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QGridLayout, QLineEdit, QMessageBox, QFrame, QSizePolicy,
    QApplication, QFileDialog
)
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QFont, QDoubleValidator
import os  # <-- Added for path handling


# Matplotlib imports for embedding the chart
from matplotlib.figure import Figure
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas


# --- Matplotlib Canvas Widget ---

class MplCanvas(FigureCanvas):
    """A custom widget to embed a Matplotlib figure."""

    def __init__(self, parent=None, width=5, height=4, dpi=100):
        self.fig = Figure(figsize=(width, height), dpi=dpi)
        self.axes = self.fig.add_subplot(111)
        super().__init__(self.fig)
        self.setParent(parent)
        self.fig.tight_layout()


# --- Conduct New Test Widget ---

class DemoRun(QWidget):
    """
    Interface for configuring and running a shock dyno test.
    Simulates real-time data acquisition and plotting.
    """

    def __init__(self, switch_callback, parent=None):
        super().__init__(parent)
        self.switch_callback = switch_callback
        self.is_running = False
        self.current_step = 0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_plot)
        self.data_storage = pd.DataFrame(columns=['Time (s)', 'Displacement (mm)', 'Force (N)'])

        # Initialize instance variables
        self.double_validator = QDoubleValidator(self)
        self.double_validator.setBottom(0.0)
        self.working_directory = ""  # Stores the selected output path

        self.init_ui()
        self.plot_canvas.axes.set_title("Real-Time Data (Force vs. Displacement)")
        self.plot_canvas.draw()

    def init_ui(self):

        """Sets up the layout for test configuration and plotting."""
        main_layout = QVBoxLayout(self)

        # 1. Header and Back Button
        header_layout = QHBoxLayout()
        title_label = QLabel("Demo Mode")
        title_label.setFont(QFont("Helvetica", 16, QFont.Weight.Bold))
        header_layout.addWidget(title_label)

        btn_back = QPushButton("Back to Menu")
        btn_back.setObjectName("BackBtn")
        btn_back.clicked.connect(self.switch_callback)
        btn_back.setFixedSize(120, 40)
        header_layout.addWidget(btn_back)

        main_layout.addLayout(header_layout)
        main_layout.addSpacing(10)

        # 2. Main Layout (Config on Left, Plot on Right)
        run_layout = QHBoxLayout()

        # --- Test Configuration Panel (Left) ---
        config_frame = QFrame()
        config_frame.setFrameShape(QFrame.Shape.StyledPanel)
        config_frame.setFrameShadow(QFrame.Shadow.Raised)
        config_layout = QGridLayout(config_frame)
        config_frame.setMinimumWidth(300)

        # Input fields dictionary to easily access values
        self.inputs = {}

        # Working Directory Selection (Row 0) ---

        self.dir_display = QLineEdit("Select Working Directory...")
        self.dir_display.setReadOnly(True)  # Path should be selected, not manually typed
        config_layout.addWidget(self.dir_display, 0, 0, 1, 2)

        self.btn_browse_dir = QPushButton("Browse")
        self.btn_browse_dir.clicked.connect(self.select_working_directory)
        self.btn_browse_dir.setFont(QFont("Arial", 10))
        self.btn_browse_dir.setFixedSize(75, 50)
        config_layout.addWidget(self.btn_browse_dir, 1, 0, 1, 2)

        # Configuration Inputs
        self.add_config_input(config_layout, 2, "Customer Name:", "NA", "customer_name", is_numeric=False)
        self.add_config_input(config_layout, 2, "Brand:", "NA", "brand", is_numeric=False)
        self.add_config_input(config_layout, 3, "Model:", "NA", "model", is_numeric=False)
        self.add_config_input(config_layout, 4, "Tune Number:", "NA", "cycles", is_numeric=False)
        self.add_config_input(config_layout, 5, "Stroke Length (mm):", "60", "stroke_length", is_numeric=True)

        # Status Label
        self.status_label = QLabel("Status: Ready to Configure")
        self.status_label.setObjectName("StatusLabel")
        config_layout.addWidget(self.status_label, 6, 0, 1, 2)

        # Run/Stop Button (Row 7)
        self.btn_run_stop = QPushButton("Start Test")
        self.btn_run_stop.clicked.connect(self.toggle_test)
        self.btn_run_stop.setStyleSheet("background-color: #2196F3; color: white; padding: 10px;")
        # NEW: Set fixed height for the main action button
        self.btn_run_stop.setFixedHeight(40)
        self.btn_run_stop.setFont(QFont("Arial", 5))
        config_layout.addWidget(self.btn_run_stop, 7, 0, 1, 2)

        # NEW: Save Button
        self.btn_save = QPushButton("Save Last Test Data")
        self.btn_save.clicked.connect(self.save_data)
        self.btn_save.setEnabled(False)  # Disabled until a test is complete
        self.btn_save.setStyleSheet("background-color: #008CBA; color: white; padding: 10px;")
        config_layout.addWidget(self.btn_save, 8, 0, 1, 2)

        config_layout.setRowStretch(9, 1)  # Adjusted row stretch index
        run_layout.addWidget(config_frame)

        # --- Plot Canvas (Right) ---
        self.plot_canvas = MplCanvas(self)
        run_layout.addWidget(self.plot_canvas)

        main_layout.addLayout(run_layout)

    def add_config_input(self, layout: QGridLayout, row: int, label: str, default_value: str, key: str,
                         is_numeric=True):
        """
        Helper to add a label and QLineEdit pair to the configuration grid.
        Applies a validator only if is_numeric is True.
        """
        layout.addWidget(QLabel(label), row, 0)
        line_edit = QLineEdit()
        line_edit.setText(default_value)

        # Only set the validator for numeric inputs
        if is_numeric:
            line_edit.setValidator(self.double_validator)

        self.inputs[key] = line_edit
        layout.addWidget(line_edit, row, 1)

    def select_working_directory(self):
        """Opens a file dialog to select the working directory."""
        # Start the dialog in the current working directory if not set
        start_dir = self.working_directory if self.working_directory else os.getcwd()

        directory = QFileDialog.getExistingDirectory(
            self,
            "Select Working Directory for Dyno Data",
            start_dir,
            QFileDialog.ShowDirsOnly | QFileDialog.DontResolveSymlinks
        )

        if directory:
            self.working_directory = directory
            self.dir_display.setText(directory)
            QMessageBox.information(self, "Directory Selected", f"Working directory set to:\n{directory}")

    # --- Test Control Logic ---

    def toggle_test(self):
        """Starts or stops the simulated dyno test."""
        if self.is_running:
            self.stop_test()
        else:
            self.start_test()

    def start_test(self):
        """Initializes and begins the simulation."""
        try:
            # 1. Read and validate configuration
            freq = float(self.inputs['frequency'].text())
            amp = float(self.inputs['amplitude'].text())
            duration = float(self.inputs['duration'].text())

            if freq <= 0 or amp <= 0 or duration <= 0:
                raise ValueError("All test parameters must be positive.")

            # 2. Setup simulation parameters
            self.test_duration = duration
            self.start_time = time.time()
            self.sampling_rate = 50  # Hz
            self.time_interval = 1.0 / self.sampling_rate
            self.max_steps = int(duration * self.sampling_rate)
            self.current_step = 0
            self.data_storage = pd.DataFrame(columns=['Time (s)', 'Displacement (mm)', 'Force (N)'])

            # 3. UI Updates
            self.is_running = True
            self.btn_run_stop.setText("Stop Test (Running)")
            self.btn_run_stop.setStyleSheet("background-color: #F44336; color: white; padding: 10px;")
            self.btn_save.setEnabled(False)  # Disable save while running
            self.status_label.setText(f"Status: Running Test @ {freq} Hz...")

            # 4. Start timer for real-time updates
            self.timer.start(int(self.time_interval * 1000))  # Timer in milliseconds

            self.setup_plot_limits(amp)  # Setup plot limits before starting

        except ValueError as e:
            QMessageBox.critical(self, "Configuration Error", f"Invalid input value: {e}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"An unexpected error occurred: {e}")

    def stop_test(self):
        """Stops the simulation and finalizes the test."""
        self.timer.stop()
        self.is_running = False
        self.btn_run_stop.setText("Start Test (Finished)")
        self.btn_run_stop.setStyleSheet("background-color: #4CAF50; color: white; padding: 10px;")
        self.status_label.setText(f"Status: Test Complete. {len(self.data_storage)} points recorded.")
        self.btn_save.setEnabled(True)  # Enable saving after test completes

        QMessageBox.information(self, "Test Complete",
                                f"Test finished successfully. Recorded {len(self.data_storage)} data points.")

    def save_data(self):
        """Opens a file dialog to save the recorded dyno data to a CSV/TXT file."""
        if self.data_storage.empty:
            QMessageBox.warning(self, "Save Error", "No data available to save. Run a test first.")
            return

        # Use QFileDialog to get save location
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Dyno Test Data",
            f"shock_dyno_test_{int(time.time())}.csv",
            "CSV Files (*.csv);;Text Files (*.txt);;All Files (*)"
        )

        if file_path:
            try:
                # Prepare data for saving with simplified headers as requested
                # Ensure only Force and Displacement (and Time) are saved with generic names
                data_to_save = self.data_storage.rename(columns={
                    'Displacement (mm)': 'Displacement',
                    'Force (N)': 'Force'
                })

                # Save data. Using index=False ensures only data and headers are written.
                # Use a comma delimiter for CSV (which is a form of text file).
                data_to_save.to_csv(file_path, index=False)

                QMessageBox.information(self, "Save Successful",
                                        f"Data successfully saved to:\n{file_path}")
            except Exception as e:
                QMessageBox.critical(self, "Save Error", f"Failed to save data: {e}")

    def setup_plot_limits(self, amplitude):
        """Sets up the initial plot configuration."""
        ax = self.plot_canvas.axes
        ax.clear()
        ax.set_xlim(-amplitude * 1.1, amplitude * 1.1)
        ax.set_ylim(-10000, 10000)  # Assumed max force range for example
        ax.set_xlabel("Displacement (mm)")
        ax.set_ylabel("Force (N)")
        ax.grid(True, linestyle=':', alpha=0.5)
        ax.set_title("Real-Time Data (Force vs. Displacement)")

        # Initialize line object for plotting efficiency
        self.line, = ax.plot([], [], 'r-')
        self.plot_canvas.draw()

    def update_plot(self):
        """Generates new data points and updates the plot in real-time."""
        if self.current_step >= self.max_steps:
            self.stop_test()
            return

        # 1. Generate new data point (Simulation)
        elapsed_time = time.time() - self.start_time
        freq = float(self.inputs['frequency'].text())
        amp = float(self.inputs['amplitude'].text())

        # Sinusoidal displacement based on time
        displacement = amp * np.sin(2 * np.pi * freq * elapsed_time)
        velocity = 2 * np.pi * freq * amp * np.cos(2 * np.pi * freq * elapsed_time)

        # Simplified Force model (Velocity proportional damping with slight offset)
        # This simulates the Force vs. Position (Displacement) data
        force = 50 * velocity + 1000 * np.sin(2 * np.pi * freq * elapsed_time / 2)

        new_data = {
            'Time (s)': elapsed_time,
            'Displacement (mm)': displacement,
            'Force (N)': force
        }

        # 2. Append new data (Efficient way to add row to DataFrame)
        self.data_storage.loc[len(self.data_storage)] = new_data

        # 3. Update plot data
        displacement_data = self.data_storage['Displacement (mm)'].values
        force_data = self.data_storage['Force (N)'].values

        self.line.set_data(displacement_data, force_data)

        # Update status label
        progress = (self.current_step / self.max_steps) * 100
        self.status_label.setText(f"Status: Running... Progress: {progress:.1f}%")

        self.plot_canvas.draw()
        self.current_step += 1


# --- Execution (for standalone testing) ---
if __name__ == "__main__":
    app = QApplication(sys.argv)


    def mock_switch_callback():
        print("Switched back to main menu (mock)")


    test_tool = DemoRun(switch_callback=mock_switch_callback)
    test_tool.setWindowTitle("Demo Test")
    test_tool.show()

    sys.exit(app.exec())
