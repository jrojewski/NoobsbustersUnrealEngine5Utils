"""Module for handling the GUI of the application."""

import os
import queue
import threading
import sys
import ctypes
import tkinter as tk
import tkinter.font as tkfont
from tkinter import filedialog, messagebox
from dataclasses import dataclass
from types import SimpleNamespace
from ttkbootstrap import Style

from src.utils.log_utils import add_log
from src.utils.path_detection import detect_tool_paths
from src.utils.resource_utils import resource_path
from src.buttons import clean_project_files
from src.buttons.configure_essential_plugins.configure_essential_plugins import (
        configure_essential_plugins
)
from src.buttons.generate_target_file import create_target_cs_file
from src.buttons.initialize_project_framework import initialize_project_framework
from src.buttons.optimize_build_size.optimize_build_size import optimize_build_size
from src.settings import save_settings, load_settings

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

@dataclass
class ButtonConfig:
    """Configuration for a button"""

    text: str
    command: callable
    width: int = 30
    pady: int = 2

# Entry name -> name of the executable shown in the logs and in the file dialog
TOOL_PATH_ENTRIES = {
    "unrealeditorcmdpath": "UnrealEditor-Cmd",
    "unrealselectorpath": "UnrealVersionSelector",
    "vswherepath": "vswhere",
}

class GUI:
    """Main GUI manager class"""

    def __init__(self):
        self.log_queue = queue.Queue()
        self.operation_running = threading.Event()

        self.window = tk.Tk()
        Style(theme="darkly")
        self.window.title("Noobsbusters Unreal Engine 5 Utils")
        self.window.config(padx=30, pady=25)
        self.window.resizable(False, False)
        self.set_window_icon()

        self.ui = SimpleNamespace(
            frames={},
            labels={},
            entries={},
            browse_buttons={},
            checkbuttons={},
            buttons={},
            text_log=None,
        )

        self.create_logo_canvas()
        self.create_frames()
        self.create_labels()
        self.create_entries()
        self.create_checkbuttons()
        self.create_buttons()
        self.create_text_log()

        self.poll_log_queue()

        load_settings(self.ui.entries, self.ui.checkbuttons, self.ui.text_log)
        self._autodetect_tool_paths()

        self.window.protocol("WM_DELETE_WINDOW", self.on_close)

        self.window.mainloop()

    def set_window_icon(self):
        """Sets custom icon for title bar and taskbar."""

        ico_path = resource_path("assets", "logo.ico")
        png_path = resource_path("assets", "logo.png")

        if sys.platform == "win32":
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("NoobsbustersUE5Utils")

            if os.path.exists(ico_path):
                self.window.iconbitmap(ico_path.replace("\\", "/"))
            else:
                add_log(self, "Icon .ico not found")

        if os.path.exists(png_path):
            icon_image = tk.PhotoImage(file=png_path)
            self.window.iconphoto(True, icon_image)
            self.window.icon_image = icon_image
        else:
            add_log(self, "Icon .png not found")

    def on_close(self):
        """Handles the window close event"""

        if self.operation_running.is_set() and not messagebox.askyesno(
                "Operation in progress",
                "An operation is still running.\n\n"
                "Closing now may leave project files partially written or corrupted, "
                "and started processes (MSBuild, Unreal Editor) will keep running "
                "in the background.\n\nClose anyway?",
                icon=messagebox.WARNING,
                parent=self.window):
            return

        save_settings(self.ui.entries, self.ui.checkbuttons, self.ui.text_log)
        self.window.destroy()

    def create_logo_canvas(self):
        """Creates a canvas with the logo image"""

        logo = {}
        logo["canvas"] = tk.Canvas(height=200, width=200)
        logo["image"] = tk.PhotoImage(file=resource_path("assets", "logo.png"))
        logo["canvas"].image = logo["image"]
        logo["canvas"].create_image(100, 100, image=logo["image"])
        logo["canvas"].pack(pady = 15, expand = True)

    def create_frame(self, name : str, fill : tk = tk.BOTH, pady : int = 2):
        """Creates a frame with the given name"""

        self.ui.frames[name] = tk.Frame(self.window)
        self.ui.frames[name].pack(fill=fill, pady=pady)

    def create_frames(self):
        """Creates the frames for the labels, entries, checkbuttons and buttons"""

        self.ui.frames = {}
        self.create_frame("projectname")
        self.create_frame("unrealeditorcmdpath")
        self.create_frame("unrealselectorpath")
        self.create_frame("vswherepath")
        self.create_frame("prefix")
        self.create_frame("charactercheckbutton")
        self.create_frame("gamemodebasecheckbutton")
        self.create_frame("spectatorclassescheckbutton")
        self.create_frame("publicprivatecheckbutton")
        self.create_frame("buttons", fill=tk.BOTH, pady=10)

    def create_label(self, name : str, text : str, side : tk = tk.LEFT, padx : int = 10):
        """Creates a label with the given name and text"""

        self.labels[name] = tk.Label(self.ui.frames[name], text=text)
        self.labels[name].pack(side=side, padx=padx)

    def create_labels(self):
        """Creates the labels for the project name, engine path, prefix and checkbutton"""

        self.labels = {}
        self.create_label("projectname", "Project name:")
        self.create_label("unrealeditorcmdpath", "UnrealEditor-Cmd path:")
        self.create_label("unrealselectorpath", "UnrealVersionSelector path:")
        self.create_label("vswherepath", "vswhere path:")
        self.create_label("prefix", "Prefix:")
        self.create_label("charactercheckbutton", "Create Character class instead of Pawn?:")
        self.create_label("gamemodebasecheckbutton", "Use GameModeBase class instead of GameMode?:")
        self.create_label("spectatorclassescheckbutton", "Create Spectator classes?:")
        self.create_label("publicprivatecheckbutton", "Use Public/Private directory structure?:")

    def create_entry(self, name : str, width : int = 100, side=tk.RIGHT):
        """Creates an entry with the given name"""

        self.ui.entries[name] = tk.Entry(self.ui.frames[name], width=width)
        self.ui.entries[name].pack(side=side)

    def create_entries(self):
        """Creates the entries for the project name, engine path and prefix"""

        self.ui.entries = {}
        self.create_entry("projectname")
        self.ui.entries["projectname"].focus()
        for name in TOOL_PATH_ENTRIES:
            self._create_path_entry(name)
        self.create_entry("prefix")

    def _create_path_entry(self, name : str, width : int = 100, gap : int = 5):
        """Creates an entry with a Browse... button, together as wide as a regular entry"""

        button = tk.Button(self.ui.frames[name], text="Browse...",
                           command=lambda: self._browse_tool_path(name))
        button.pack(side=tk.RIGHT, padx=(gap, 0))
        self.ui.browse_buttons[name] = button

        self.create_entry(name, width=width)
        char_width = tkfont.nametofont(self.ui.entries[name].cget("font")).measure("0")
        shrink = round((button.winfo_reqwidth() + gap) / max(char_width, 1))
        self.ui.entries[name].config(width=max(width - shrink, 10))

    def _browse_tool_path(self, name : str):
        """Opens a file dialog to pick the executable for the given path entry"""

        exe_name = TOOL_PATH_ENTRIES[name]
        current = self.ui.entries[name].get().strip().strip('"')
        initial_dir = os.path.dirname(current) if current else ""
        if not os.path.isdir(initial_dir):
            initial_dir = os.environ.get("ProgramFiles", "")

        selected = filedialog.askopenfilename(
            parent=self.window,
            title=f"Select {exe_name}.exe",
            initialdir=initial_dir,
            initialfile=f"{exe_name}.exe",
            filetypes=[(f"{exe_name}.exe", f"{exe_name}.exe"),
                       ("Executables", "*.exe"),
                       ("All files", "*.*")],
        )
        if selected:
            self.ui.entries[name].delete(0, tk.END)
            self.ui.entries[name].insert(0, os.path.normpath(selected))

    def _autodetect_tool_paths(self):
        """Fills empty or invalid tool path entries with auto-detected paths
        (saved paths that still point to an existing file are kept)"""

        empty = [name for name in TOOL_PATH_ENTRIES
                 if not os.path.isfile(self.ui.entries[name].get().strip().strip('"'))]
        if not empty:
            return

        try:
            detected = detect_tool_paths(self.ui.entries["projectname"].get().strip())
        except Exception as error:  # pylint: disable=broad-exception-caught
            add_log(self, f"Auto-detection of tool paths failed: {error!r}")
            return

        for name in empty:
            exe_name = TOOL_PATH_ENTRIES[name]
            old_path = self.ui.entries[name].get().strip()
            if detected.get(name):
                self.ui.entries[name].delete(0, tk.END)
                self.ui.entries[name].insert(0, detected[name])
                replaced = f" (saved path not found: {old_path})" if old_path else ""
                add_log(self, f"Auto-detected {exe_name}: {detected[name]}{replaced}")
            elif old_path:
                add_log(self, f"{exe_name} not found at {old_path} and could not be "
                              "auto-detected. Use Browse... to select it.")
            else:
                add_log(self, f"Could not auto-detect {exe_name}. Use Browse... to select it.")

    def create_checkbutton(self, name : str, frame_name : str):
        """Creates a checkbutton with the given name"""

        self.ui.checkbuttons[name] = CheckButtonItem(
            self.ui.frames[frame_name])
        self.ui.checkbuttons[name].get_widget().pack(side=tk.RIGHT)

    def create_checkbuttons(self):
        """Creates the checkbuttons for the character class"""

        self.ui.checkbuttons = {}
        self.create_checkbutton("character", "charactercheckbutton")
        self.create_checkbutton("gamemodebase", "gamemodebasecheckbutton")
        self.create_checkbutton("spectatorclasses", "spectatorclassescheckbutton")
        self.create_checkbutton("publicprivate", "publicprivatecheckbutton")

    def create_button(self, name: str, config: ButtonConfig):
        """Creates a button with the given name, text and command"""

        self.ui.buttons[name] = tk.Button(
            self.ui.frames["buttons"],
            text=config.text,
            command=config.command,
            width=config.width,
        )
        self.ui.buttons[name].pack(pady=config.pady)

    def create_buttons(self):
        """Creates the buttons for the core classes,
        minimal plugins setup, smaller build size setup
        and delete temp files scripts"""

        self.ui.buttons = {}
        self.create_button(
            "Initialize Project Framework",
            ButtonConfig(
                text="Initialize Project Framework",
                command=lambda: self.run_in_thread(
                    initialize_project_framework.initialize, self
                ),
            ),
        )
        self.create_button("Configure Essential Plugins",
            ButtonConfig(
            text="Configure Essential Plugins",
            command=lambda: self.run_in_thread(configure_essential_plugins, self)
        ))
        self.create_button("Optimize Build Size",
            ButtonConfig(
            text="Optimize Build Size",
            command=lambda: self.run_in_thread(optimize_build_size, self)
        ))
        self.create_button("Generate Target File",
            ButtonConfig(
            text="Generate Target File",
            command=lambda: self.run_in_thread(create_target_cs_file, self)
        ))
        self.create_button("Clean Project Files",
            ButtonConfig(
            text="Clean Project Files",
            command=lambda: self.run_in_thread(clean_project_files.clean_project_files,
                                                self, ask_confirmation=True)
        ))

    def create_text_log(self):
        """Creates the text log widget"""

        self.ui.text_log = tk.Text(width=150, height=10)
        self.ui.text_log.config(state=tk.DISABLED)
        self.ui.text_log.pack()

    def enable_buttons(self):
        """Enables all buttons"""

        for button in self.ui.buttons.values():
            button.config(state=tk.NORMAL)

    def disable_buttons(self):
        """Disables all buttons"""

        for button in self.ui.buttons.values():
            button.config(state=tk.DISABLED)

    def poll_log_queue(self):
        """Pull pending log messages from queue and append to text widget (main thread)."""
        try:
            while True:
                msg = self.log_queue.get_nowait()
                self.ui.text_log.config(state=tk.NORMAL)
                self.ui.text_log.insert(tk.END, msg + "\n")
                self.ui.text_log.see(tk.END)
                self.ui.text_log.config(state=tk.DISABLED)
        except queue.Empty:
            pass

        self.window.after(10, self.poll_log_queue)

    def post_log(self, msg: str):
        """Thread-safe way to log from any thread."""
        self.log_queue.put(msg)

    def run_in_thread(self, command, *args, **kwargs):
        """Run a function in a daemon thread; disable/enable buttons safely."""
        def worker():
            try:
                command(*args, **kwargs)
            except Exception as error:  # pylint: disable=broad-exception-caught
                # Never let an unexpected error kill the worker silently
                self.post_log(f"Unexpected error: {error!r}")
            finally:
                self.operation_running.clear()
                self.window.after(0, self.enable_buttons)

        self.operation_running.set()
        self.disable_buttons()
        threading.Thread(target=worker, daemon=True).start()
