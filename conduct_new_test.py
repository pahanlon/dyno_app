import sys
import time
import numpy as np
import pandas as pd
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QGridLayout, QLineEdit, QMessageBox, QFrame, QSizePolicy,
    QApplication, QFileDialog  # <-- Added QFileDialog
)
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QFont, QDoubleValidator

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

class ConductNewTest(QWidget):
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

        # Initialize the validator before UI setup
        self.double_validator = QDoubleValidator(self)
        self.double_validator.setBottom(0.0)  # Assume physical parameters must be positive

        self.init_ui()
        self.plot_canvas.axes.set_title("Real-Time Data (Force vs. Displacement)")
        self.plot_canvas.draw()

    def init_ui(self):
        """Sets up the layout for test configuration and plotting."""
        main_layout = QVBoxLayout(self)

        # 1. Header and Back Button
        header_layout = QHBoxLayout()
        title_label = QLabel("Run Shock Dyno Test (Configuration & Real-Time Data)")
        title_label.setFont(QFont("Helvetica", 16, QFont.Weight.Bold))
        header_layout.addWidget(title_label)

        btn_back = QPushButton("Back to Menu")
        btn_back.setObjectName("BackBtn")
        btn_back.clicked.connect(self.switch_callback)
        btn_back.setFixedSize(120, 30)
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

        # Configuration Inputs
        self.add_config_input(config_layout, 0, "Frequency (Hz):", "2.0", "frequency")
        self.add_config_input(config_layout, 1, "Amplitude (mm):", "25", "amplitude")
        self.add_config_input(config_layout, 2, "Test Duration (s):", "30", "duration")
        self.add_config_input(config_layout, 3, "Cycle Count:", "60", "cycles")

        # Status Label
        self.status_label = QLabel("Status: Ready to Configure")
        self.status_label.setObjectName("StatusLabel")
        config_layout.addWidget(self.status_label, 4, 0, 1, 2)

        # Run/Stop Button
        self.btn_run_stop = QPushButton("Start Test")
        self.btn_run_stop.clicked.connect(self.toggle_test)
        self.btn_run_stop.setStyleSheet("background-color: #2196F3; color: white; padding: 10px;")
        config_layout.addWidget(self.btn_run_stop, 5, 0, 1, 2)

        # NEW: Save Button
        self.btn_save = QPushButton("Save Last Test Data")
        self.btn_save.clicked.connect(self.save_data)
        self.btn_save.setEnabled(False)  # Disabled until a test is complete
        self.btn_save.setStyleSheet("background-color: #008CBA; color: white; padding: 10px;")
        config_layout.addWidget(self.btn_save, 6, 0, 1, 2)

        config_layout.setRowStretch(7, 1)  # Adjusted row stretch index
        run_layout.addWidget(config_frame)

        # --- Plot Canvas (Right) ---
        self.plot_canvas = MplCanvas(self)
        run_layout.addWidget(self.plot_canvas)

        main_layout.addLayout(run_layout)

    def add_config_input(self, layout: QGridLayout, row: int, label: str, default_value: str, key: str):
        """Helper to add a label and QLineEdit pair to the configuration grid."""
        layout.addWidget(QLabel(label), row, 0)
        line_edit = QLineEdit()
        line_edit.setText(default_value)
        # Use the validator defined in __init__
        line_edit.setValidator(self.double_validator)
        self.inputs[key] = line_edit
        layout.addWidget(line_edit, row, 1)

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


    test_tool = ConductNewTest(switch_callback=mock_switch_callback)
    test_tool.setWindowTitle("New Test Tool Test")
    test_tool.show()
    test_tool.resize(900, 700)

    sys.exit(app.exec())
