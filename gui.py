"""Module handling the GUI of the application"""

import os
import shutil
import tkinter as tk
from tkinter import messagebox

class GUI:
    """Main GUI manager class"""

    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Noobsbusters Unreal Engine 5 Utils")
        self.window.config(padx=30, pady=25)

        self.create_logo_canvas()
        self.create_frames()
        self.create_labels()
        self.create_entries()
        self.create_checkbuttons()
        self.create_buttons()

        self.window.mainloop()

    def create_logo_canvas(self):
        """Creates a canvas with the logo image"""

        self.logo = {}
        self.logo["canvas"] = tk.Canvas(height=200, width=200)
        self.logo["image"] = tk.PhotoImage(file="logo.png")
        self.logo["canvas"].create_image(100, 100, image=self.logo["image"])
        self.logo["canvas"].pack(pady = 15, expand = True)

    def create_frames(self):
        """Creates the frames for the labels, entries, checkbuttons and buttons"""

        self.frames = {}
        self.frames["projectname"] = tk.Frame(self.window)
        self.frames["projectname"].pack(fill=tk.BOTH, pady=2)
        self.frames["enginepath"] = tk.Frame(self.window)
        self.frames["enginepath"].pack(fill=tk.BOTH, pady=2)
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
        self.labels["projectname"].pack(side = tk.LEFT)
        self.labels["enginepath"] = tk.Label(self.frames["enginepath"], text="Engine path:")
        self.labels["enginepath"].pack(side = tk.LEFT)
        self.labels["prefix"] = tk.Label(self.frames["prefix"], text="Prefix:")
        self.labels["prefix"].pack(side = tk.LEFT)
        self.labels["charactercheckbutton"] = tk.Label(self.frames["charactercheckbutton"],
                                                   text="Create Character class instead of Pawn?:")
        self.labels["charactercheckbutton"].pack(side = tk.LEFT)

    def create_entries(self):
        """Creates the entries for the project name, engine path and prefix"""

        self.entries = {}
        self.entries["projectname"] = tk.Entry(self.frames["projectname"], width=35)
        self.entries["projectname"].pack(side = tk.RIGHT)
        self.entries["projectname"].focus()
        self.entries["enginepath"] = tk.Entry(self.frames["enginepath"], width=35)
        self.entries["enginepath"].pack(side = tk.RIGHT)
        self.entries["prefix"] = tk.Entry(self.frames["prefix"], width=35)
        self.entries["prefix"].pack(side = tk.RIGHT)

    def create_checkbuttons(self):
        """Creates the checkbutton for the character class"""

        self.checkbuttons = {}
        self.checkbuttons["character"] = tk.Checkbutton(self.frames["charactercheckbutton"])
        self.checkbuttons["character"].pack()

    def create_buttons(self):
        """Creates the buttons for the core classes,
        minimal plugins setup, smaller build size setup
        and delete temp files scripts"""

        self.buttons = {}
        self.buttons["Create Core Classes"] = tk.Button(self.frames["buttons"],
                                                  text="Create Core Classes",
                                                  command=self.delete_temp_files, width = 20)
        self.buttons["Create Core Classes"].pack(pady=2)
        self.buttons["Minimal Plugins Setup"] = tk.Button(self.frames["buttons"],
                                                  text="Minimal Plugins Setup",
                                                  command=self.delete_temp_files, width = 20)
        self.buttons["Minimal Plugins Setup"].pack(pady=2)
        self.buttons["Smaller Build Size Setup"] = tk.Button(self.frames["buttons"],
                                                  text="Smaller Build Size Setup",
                                                  command=self.delete_temp_files, width = 20)
        self.buttons["Smaller Build Size Setup"].pack(pady=2)
        self.buttons["Delete Temp Files"] = tk.Button(self.frames["buttons"],
                                                  text="Delete Temp Files",
                                                  command=self.delete_temp_files, width = 20)
        self.buttons["Delete Temp Files"].pack(pady=2)

    def delete_temp_files(self):
        """Deletes the temp files
        .vs, Binaries, DerivedDataCache, Intermediate, Saved"""

        vsPath = (os.getcwd()[:-7] + ".vs")
        BinariesPath = (os.getcwd()[:-7] + "Binaries")
        DerivedDataCachePath = (os.getcwd()[:-7] + "DerivedDataCache")
        IntermediatePath = (os.getcwd()[:-7] + "Intermediate")
        SavedPath = (os.getcwd()[:-7] + "Saved")

        NumOfDirsDeleted = 0
        NumOfDirsDeleted += self.delete_dir(vsPath)
        NumOfDirsDeleted += self.delete_dir(BinariesPath)
        NumOfDirsDeleted += self.delete_dir(DerivedDataCachePath)
        NumOfDirsDeleted += self.delete_dir(IntermediatePath)
        NumOfDirsDeleted += self.delete_dir(SavedPath)

        if NumOfDirsDeleted == 0:
            messagebox.showinfo(title="Oops", message="No temp files to delete!")
        elif NumOfDirsDeleted == 5:
            messagebox.showinfo(title="Oops", message="Temp files have been deleted!")
        else:
            messagebox.showinfo(title="Oops", message="Not all Temp files have been deleted!")

    def delete_dir(self, path):
        """Placeholder function"""

        if os.path.exists(path):
            shutil.rmtree(path)
            print(f"The directory {path} has been deleted.")
            return 1
        else:
            print(f"The directory {path} does not exist.")
            return 0
