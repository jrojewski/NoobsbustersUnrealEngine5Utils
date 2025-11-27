"""Module for handling the GUI of the application."""

import tkinter as tk
from ttkbootstrap import Style
import delete_files
from settings import save_settings, load_settings

class GUI:
    """Main GUI manager class"""

    def __init__(self):
        self.window = tk.Tk()
        Style(theme="darkly")
        self.window.title("Noobsbusters Unreal Engine 5 Utils")
        self.window.config(padx=30, pady=25)
        self.window.resizable(False, False)

        self.create_logo_canvas()
        self.create_frames()
        self.create_labels()
        self.create_entries()
        self.create_checkbuttons()
        self.create_buttons()
        self.create_text_log()

        load_settings(self.entries, self.checkbuttons, self.text_log)

        self.window.protocol("WM_DELETE_WINDOW", self.on_close)

        self.window.mainloop()

    def on_close(self):
        """Handles the window close event"""

        save_settings(self.entries, self.checkbuttons, self.text_log)
        self.window.destroy()

    def create_logo_canvas(self):
        """Creates a canvas with the logo image"""

        logo = {}
        logo["canvas"] = tk.Canvas(height=200, width=200)
        logo["image"] = tk.PhotoImage(file="logo.png")
        logo["canvas"].image = logo["image"]
        logo["canvas"].create_image(100, 100, image=logo["image"])
        logo["canvas"].pack(pady = 15, expand = True)

    def create_frames(self):
        """Creates the frames for the labels, entries, checkbuttons and buttons"""

        self.frames = {}
        self.frames["projectname"] = tk.Frame(self.window)
        self.frames["projectname"].pack(fill=tk.BOTH, pady=2)
        self.frames["unrealselectorpath"] = tk.Frame(self.window)
        self.frames["unrealselectorpath"].pack(fill=tk.BOTH, pady=2)
        self.frames["prefix"] = tk.Frame(self.window)
        self.frames["prefix"].pack(fill=tk.BOTH, pady=2)
        self.frames["charactercheckbutton"] = tk.Frame(self.window)
        self.frames["charactercheckbutton"].pack(fill=tk.BOTH, pady=2)
        self.frames["buttons"] = tk.Frame(self.window)
        self.frames["buttons"].pack(fill=tk.BOTH, pady=10)

    def create_labels(self):
        """Creates the labels for the project name, engine path, prefix and checkbutton"""

        self.labels = {}
        self.labels["projectname"] = tk.Label(self.frames["projectname"], text="Project name:")
        self.labels["projectname"].pack(side = tk.LEFT, padx=10)
        self.labels["unrealselectorpath"] = tk.Label(self.frames["unrealselectorpath"],
                                                        text="UnrealVersionSelector path:")
        self.labels["unrealselectorpath"].pack(side = tk.LEFT, padx=10)
        self.labels["prefix"] = tk.Label(self.frames["prefix"], text="Prefix:")
        self.labels["prefix"].pack(side = tk.LEFT, padx=10)
        self.labels["charactercheckbutton"] = tk.Label(self.frames["charactercheckbutton"],
                                                   text="Create Character class instead of Pawn?:")
        self.labels["charactercheckbutton"].pack(side = tk.LEFT, padx=10)

    def create_entries(self):
        """Creates the entries for the project name, engine path and prefix"""

        self.entries = {}
        self.entries["projectname"] = tk.Entry(self.frames["projectname"], width=100)
        self.entries["projectname"].pack(side = tk.RIGHT)
        self.entries["projectname"].focus()
        self.entries["unrealselectorpath"] = tk.Entry(self.frames["unrealselectorpath"],
                                                        width=100)
        self.entries["unrealselectorpath"].pack(side = tk.RIGHT)
        self.entries["prefix"] = tk.Entry(self.frames["prefix"], width=100)
        self.entries["prefix"].pack(side = tk.RIGHT)

    def create_checkbuttons(self):
        """Creates the checkbutton for the character class"""

        self.checkbuttons = {}
        self.checkbuttons["character"] = CheckButtonItem(self.frames["charactercheckbutton"])
        self.checkbuttons["character"].get_widget().pack()

    def create_buttons(self):
        """Creates the buttons for the core classes,
        minimal plugins setup, smaller build size setup
        and delete temp files scripts"""

        self.buttons = {}
        self.buttons["Create Core Classes"] = tk.Button(self.frames["buttons"],
                                                text="Create Core Classes",
                                                command=lambda:
                                                    delete_files.delete_temp_files(self,
                                                            self.entries["projectname"].get()),
                                                width = 20)
        self.buttons["Create Core Classes"].pack(pady=2)
        self.buttons["Minimal Plugins Setup"] = tk.Button(self.frames["buttons"],
                                                text="Minimal Plugins Setup",
                                                command=lambda:
                                                    delete_files.delete_temp_files(self,
                                                            self.entries["projectname"].get()),
                                                width = 20)
        self.buttons["Minimal Plugins Setup"].pack(pady=2)
        self.buttons["Smaller Build Size Setup"] = tk.Button(self.frames["buttons"],
                                                  text="Smaller Build Size Setup",
                                                  command=lambda:
                                                    delete_files.delete_temp_files(self,
                                                            self.entries["projectname"].get()),
                                                  width = 20)
        self.buttons["Smaller Build Size Setup"].pack(pady=2)
        self.buttons["Create Target file"] = tk.Button(self.frames["buttons"],
                                                  text="Create Target file",
                                                  command=lambda:
                                                    delete_files.delete_temp_files(self,
                                                            self.entries["projectname"].get()),
                                                  width = 20)
        self.buttons["Create Target file"].pack(pady=2)
        self.buttons["Delete Temp Files"] = tk.Button(self.frames["buttons"],
                                                  text="Delete Temp Files",
                                                  command=lambda:
                                                    delete_files.delete_temp_files(self,
                                                            self.entries["projectname"].get()),
                                                  width = 20)
        self.buttons["Delete Temp Files"].pack(pady=2)

    def create_text_log(self):
        """Creates the text log widget"""

        self.text_log = tk.Text(width=150, height=10)
        self.text_log.config(state=tk.DISABLED)
        self.text_log.pack()

class CheckButtonItem:
    """Custom CheckButton class to hold state variable"""

    def __init__(self, parent, **kwargs):
        self.state = tk.IntVar(value=0)
        self.widget = tk.Checkbutton(parent, variable=self.state, **kwargs)

    def set_state(self, value):
        """Sets the state of the checkbutton"""

        self.state.set(value)

    def get_state(self):
        """Gets the state of the checkbutton"""

        return self.state.get()

    def get_widget(self):
        """Gets the checkbutton widget"""

        return self.widget
