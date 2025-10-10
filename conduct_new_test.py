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
        title_label = QLabel("Run Shock Dyno Test (Configuration & Real-Time Data)")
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

        # --- NEW: Working Directory Selection (Row 0) ---
        config_layout.addWidget(QLabel("Output Folder:"), 0, 0)

        dir_controls_layout = QHBoxLayout()
        self.dir_display = QLineEdit("Select Working Directory...")
        self.dir_display.setReadOnly(True)  # Path should be selected, not manually typed

        self.btn_browse_dir = QPushButton("Browse")
        self.btn_browse_dir.clicked.connect(self.select_working_directory)
        # FIXED: Increased the size to 80x28 to ensure text and padding fit without clipping
        self.btn_browse_dir.setFixedSize(80, 28)

        dir_controls_layout.addWidget(self.dir_display)
        dir_controls_layout.addWidget(self.btn_browse_dir)
        config_layout.addLayout(dir_controls_layout, 0, 1)

        # Configuration Inputs (Rows 1-5, all indices shifted down by 1)
        self.add_config_input(config_layout, 1, "Test ID (String):", "Test_001", "test_id", is_numeric=False)
        self.add_config_input(config_layout, 2, "Frequency (Hz):", "2.0", "frequency", is_numeric=True)
        self.add_config_input(config_layout, 3, "Amplitude (mm):", "25", "amplitude", is_numeric=True)
        self.add_config_input(config_layout, 4, "Test Duration (s):", "30", "duration", is_numeric=True)
        self.add_config_input(config_layout, 5, "Cycle Count:", "60", "cycles", is_numeric=True)

        # Status Label (Row 6)
        self.status_label = QLabel("Status: Ready to Configure")
        self.status_label.setObjectName("StatusLabel")
        config_layout.addWidget(self.status_label, 6, 0, 1, 2)

        # Run/Stop Button (Row 7)
        self.btn_run_stop = QPushButton("Start Test")
        self.btn_run_stop.clicked.connect(self.toggle_test)
        self.btn_run_stop.setStyleSheet("background-color: #2196F3; color: white; padding: 10px;")
        config_layout.addWidget(self.btn_run_stop, 7, 0, 1, 2)

        # Save Button (Row 8)
        self.btn_save = QPushButton("Save Last Test Data")
        self.btn_save.clicked.connect(self.save_data)
        self.btn_save.setEnabled(False)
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

    # --- Test Control Logic (omitted for brevity, no changes) ---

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
            test_id = self.inputs['test_id'].text().strip()
            freq = float(self.inputs['frequency'].text())
            amp = float(self.inputs['amplitude'].text())
            duration = float(self.inputs['duration'].text())

            if freq <= 0 or amp <= 0 or duration <= 0:
                raise ValueError("Frequency, Amplitude, and Duration must be positive.")
            if not test_id:
                raise ValueError("Test ID cannot be empty.")
            # NOTE: Removed directory check here, as it's better to warn on save if not set.

            # 2. Setup simulation parameters
            self.test_id = test_id
            self.test_duration = duration
            self.start_time = time.time()
            self.sampling_rate = 50
            self.time_interval = 1.0 / self.sampling_rate
            self.max_steps = int(duration * self.sampling_rate)
            self.current_step = 0
            self.data_storage = pd.DataFrame(columns=['Time (s)', 'Displacement (mm)', 'Force (N)'])

            # 3. UI Updates
            self.is_running = True
            self.btn_run_stop.setText("Stop Test (Running)")
            self.btn_run_stop.setStyleSheet("background-color: #F44336; color: white; padding: 10px;")
            self.btn_save.setEnabled(False)
            self.status_label.setText(f"Status: Running Test '{test_id}' @ {freq} Hz...")

            # 4. Start timer for real-time updates
            self.timer.start(int(self.time_interval * 1000))

            self.setup_plot_limits(amp)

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
        self.status_label.setText(f"Status: Test '{self.test_id}' Complete. {len(self.data_storage)} points recorded.")
        self.btn_save.setEnabled(True)

        QMessageBox.information(self, "Test Complete",
                                f"Test '{self.test_id}' finished successfully. Recorded {len(self.data_storage)} data points.")

    def save_data(self):
        """Opens a file dialog to save the recorded dyno data to a CSV/TXT file."""
        if self.data_storage.empty:
            QMessageBox.warning(self, "Save Error", "No data available to save. Run a test first.")
            return

        # Check if working directory is set
        if not self.working_directory or not os.path.isdir(self.working_directory):
            QMessageBox.warning(self, "Directory Required",
                                "Please select a valid working directory using the 'Browse' button before saving.")
            return

        # Generate default filename using the Test ID and a timestamp
        test_id_clean = self.inputs['test_id'].text().strip().replace(' ', '_')
        default_filename = f"{test_id_clean}_{int(time.time())}.csv"

        # Use the working directory for the starting path in the Save File dialog
        initial_save_path = os.path.join(self.working_directory, default_filename)

        # Use QFileDialog to get save location
        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save Dyno Test Data",
            initial_save_path,  # Start dialog in the selected working directory
            "CSV Files (*.csv);;Text Files (*.txt);;All Files (*)"
        )

        if file_path:
            try:
                # Prepare data for saving with simplified headers
                data_to_save = self.data_storage.rename(columns={
                    'Displacement (mm)': 'Displacement',
                    'Force (N)': 'Force'
                })

                # Save data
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
