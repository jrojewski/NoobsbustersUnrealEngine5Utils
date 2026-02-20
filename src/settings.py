"""Module for functions related to settings."""

import json
import os
import sys
import tkinter as tk
from src.utils.log_utils import add_log

def settings_file_path():
    """Returns the path to the settings file."""

    if getattr(sys, 'frozen', False):
        return os.path.join(os.path.dirname(sys.executable), "settings.json")
    return os.path.join(os.path.dirname(__file__), "settings.json")

def save_settings(entries, checkbuttons, text_log):
    """Save current entry/checkbutton values to settings.json."""

    try:
        settings_data = {
            "projectname": entries["projectname"].get(),
            "unrealeditorcmdpath": entries["unrealeditorcmdpath"].get(),
            "unrealselectorpath": entries["unrealselectorpath"].get(),
            "vswherepath": entries["vswherepath"].get(),
            "prefix": entries["prefix"].get(),
            "character": checkbuttons["character"].get_state(),
            "gamemodebase": checkbuttons["gamemodebase"].get_state(),
            "spectatorclasses": checkbuttons["spectatorclasses"].get_state(),
            "publicprivate": checkbuttons["publicprivate"].get_state()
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

            if "projectname" in settings_data:
                entries["projectname"].delete(0, tk.END)
                entries["projectname"].insert(0, settings_data.get("projectname", ""))
            if "unrealeditorcmdpath" in settings_data:
                entries["unrealeditorcmdpath"].delete(0, tk.END)
                entries["unrealeditorcmdpath"].insert(0,
                                                      settings_data.get("unrealeditorcmdpath", ""))
            if "unrealselectorpath" in settings_data:
                entries["unrealselectorpath"].delete(0, tk.END)
                entries["unrealselectorpath"].insert(0, settings_data.get("unrealselectorpath", ""))
            if "vswherepath" in settings_data:
                entries["vswherepath"].delete(0, tk.END)
                entries["vswherepath"].insert(0, settings_data.get("vswherepath", ""))
            if "prefix" in settings_data:
                entries["prefix"].delete(0, tk.END)
                entries["prefix"].insert(0, settings_data.get("prefix", ""))

            checkbuttons["character"].set_state(
                1 if settings_data.get("character", False) else 0)
            checkbuttons["gamemodebase"].set_state(
                1 if settings_data.get("gamemodebase", False) else 0)
            checkbuttons["spectatorclasses"].set_state(
                1 if settings_data.get("spectatorclasses", False) else 0)
            checkbuttons["publicprivate"].set_state(
                1 if settings_data.get("publicprivate", False) else 0)
    except (OSError, ValueError, json.JSONDecodeError) as error:
        add_log(text_log, error)
