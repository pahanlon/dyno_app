import tkinter as tk
from tkinter import ttk

# Define the dimensions for the window
WINDOW_WIDTH = 500
WINDOW_HEIGHT = 400


# --- Main Application Class (Manages all screens) ---
class App(tk.Tk):
    """
    Main application window that acts as the container for all screen Frames.
    """

    def __init__(self, *args, **kwargs):
        # Initialize the main window (Tkinter root)
        tk.Tk.__init__(self, *args, **kwargs)

        self.title("Screen Switcher App")
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}")
        self.resizable(False, False)

        # Set up the container frame where all other frames (screens) will be stacked
        container = tk.Frame(self)
        container.pack(side="top", fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}

        # Instantiate all the screens and place them in the container
        for F in (MainMenuPage, SecondPage):
            page_name = F.__name__
            frame = F(parent=container, controller=self)
            self.frames[page_name] = frame

            # Place all frames in the same grid position (0, 0)
            frame.grid(row=0, column=0, sticky="nsew")

        # Show the initial screen
        self.show_frame("MainMenuPage")

    def show_frame(self, page_name):
        """
        Raises the requested frame to the top of the stack.
        """
        frame = self.frames[page_name]
        frame.tkraise()


# --- Screen 1: Main Menu ---
class MainMenuPage(tk.Frame):
    """
    The initial screen with a button to navigate to the second page.
    """

    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        self.controller = controller

        # Apply a background color to visually distinguish the screen
        self.config(bg="#E0F7FA")

        # 1. Title Label
        label = ttk.Label(self,
                          text="Main Menu Screen",
                          font=('Arial', 24, 'bold'),
                          background="#E0F7FA",
                          foreground="#00796B")
        label.pack(pady=50, padx=10)

        # 2. Navigation Button
        # This button calls the show_frame method on the main controller
        button = ttk.Button(self,
                            text="Go to Second Screen",
                            command=lambda: controller.show_frame("SecondPage"))
        button.pack(pady=20)


# --- Screen 2: Second Screen ---
class SecondPage(tk.Frame):
    """
    The second screen with a button to navigate back to the main menu.
    """

    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        self.controller = controller

        # Apply a different background color
        self.config(bg="#FFF3E0")

        # 1. Title Label
        label = ttk.Label(self,
                          text="Welcome to the Second Screen!",
                          font=('Arial', 24, 'bold'),
                          background="#FFF3E0",
                          foreground="#FF8F00")
        label.pack(pady=50, padx=10)

        # 2. Back Button
        # This button calls the show_frame method to return to the MainMenuPage
        button = ttk.Button(self,
                            text="<-- Back to Main Menu",
                            command=lambda: controller.show_frame("MainMenuPage"))
        button.pack(pady=20)


# --- Run the Application ---
if __name__ == "__main__":
    app = App()
    app.mainloop()
