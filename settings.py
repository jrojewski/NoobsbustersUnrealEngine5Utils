"""Module for functions related to settings."""

import json
import os
import tkinter as tk
from log import add_log

def settings_file_path():
    """Returns the path to the settings file."""

    return os.path.join(os.path.dirname(__file__), "settings.json")

def save_settings(entries, checkbuttons, text_log):
    """Save current entry/checkbutton values to settings.json."""

    try:
        settings_data = {
            "projectname": entries["projectname"].get(),
            "enginepath": entries["enginepath"].get(),
            "prefix": entries["prefix"].get(),
            "character": checkbuttons["character"].get_state()
        }
        with open(settings_file_path(), "w", encoding="utf-8") as file:
            json.dump(settings_data, file, indent=2)
    except (OSError, ValueError, json.JSONDecodeError) as error:
        add_log(text_log, error)

def load_settings(entries, checkbuttons, text_log):
    """Load saved entry/checkbutton values from settings.json if present."""

    try:
        if os.path.exists(settings_file_path()):
            with open(settings_file_path(), "r", encoding="utf-8") as file:
                settings_data = json.load(file)
            # restore entries if present
            if "projectname" in settings_data:
                entries["projectname"].delete(0, tk.END)
                entries["projectname"].insert(0, settings_data.get("projectname", ""))
            if "enginepath" in settings_data:
                entries["enginepath"].delete(0, tk.END)
                entries["enginepath"].insert(0, settings_data.get("enginepath", ""))
            if "prefix" in settings_data:
                entries["prefix"].delete(0, tk.END)
                entries["prefix"].insert(0, settings_data.get("prefix", ""))
            # restore checkbutton
            checkbuttons["character"].set_state(1 if settings_data.get("character", False) else 0)
    except (OSError, ValueError, json.JSONDecodeError) as error:
        add_log(text_log, error)
