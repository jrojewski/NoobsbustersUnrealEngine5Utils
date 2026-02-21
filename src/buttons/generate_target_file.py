"""Module for generating Unreal Engine Target.cs file."""

import os
import re
import threading
import tkinter as tk

from src.buttons.generate_project_files import generate_project_files
from src.utils.path_utils import get_project_root_cwd
from src.utils.log_utils import add_log


_TARGET_TEMPLATE = """using UnrealBuildTool;
using System.Collections.Generic;

public class {target_name}Target : TargetRules
{{
\tpublic {target_name}Target(TargetInfo Target) : base(Target)
\t{{
\t\tType = TargetType.Game;
\t\tDefaultBuildSettings = BuildSettingsVersion.V6;
\t\tIncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_7;
\t\tGeneratedProjectName = "{target_name}";
\t\tExtraModuleNames.Add("{project_name}");
\t}}
}}
"""


def sanitize_target_name(raw_name: str) -> str:
    """
    Keep it conservative for C# identifiers / UE target naming:
    - allow letters, digits, underscore
    - must start with letter or underscore
    """
    name = (raw_name or "").strip()
    name = re.sub(r"\s+", "", name)

    # Replace invalid chars with underscore
    name = re.sub(r"[^A-Za-z0-9_]", "_", name)

    # Ensure it starts with a letter or underscore
    if name and not re.match(r"^[A-Za-z_]", name):
        name = "_" + name

    return name


def ask_target_name_on_ui_thread(gui):
    """
    Shows a dialog to ask for the target name on the UI thread.
    Returns string or None if cancelled.
    """
    result = {"value": None}

    parent = gui.window

    dialog = tk.Toplevel(parent)
    dialog.title("Generate Target File")
    dialog.resizable(False, False)
    dialog.transient(parent)
    dialog.grab_set()

    frm = tk.Frame(dialog, padx=12, pady=12)
    frm.pack(fill="both", expand=True)

    tk.Label(frm, text="Enter Target name:").grid(row=0, column=0, sticky="w")

    entry = tk.Entry(frm, width=32)
    entry.grid(row=1, column=0, sticky="we", pady=(6, 0))
    entry.focus_set()

    btn_row = tk.Frame(frm)
    btn_row.grid(row=2, column=0, sticky="e", pady=(12, 0))

    def on_ok():
        result["value"] = entry.get()
        dialog.destroy()

    def on_cancel():
        result["value"] = None
        dialog.destroy()

    ok_btn = tk.Button(btn_row, text="OK", width=10, command=on_ok)
    cancel_btn = tk.Button(btn_row, text="Cancel", width=10, command=on_cancel)
    cancel_btn.pack(side="right")
    ok_btn.pack(side="right", padx=(0, 8))

    dialog.protocol("WM_DELETE_WINDOW", on_cancel)

    dialog.bind("<Return>", lambda _event: on_ok())
    dialog.bind("<Escape>", lambda _event: on_cancel())

    parent.update_idletasks()
    x = parent.winfo_rootx() + 50
    y = parent.winfo_rooty() + 50
    dialog.geometry(f"+{x}+{y}")

    parent.wait_window(dialog)
    return result["value"]


def get_target_name_thread_safe(gui):
    """
    Thread-safe wrapper to ask for target name on UI thread.
    """

    done = threading.Event()
    out = {"value": None}

    def runner():
        try:
            out["value"] = ask_target_name_on_ui_thread(gui)
        finally:
            done.set()

    gui.window.after(0, runner)
    done.wait()
    return out["value"]


def create_target_cs_file(gui):
    """Creates <TargetName>.Target.cs inside the project's Source directory."""
    add_log(gui, "Starting Target File generation...")

    raw = get_target_name_thread_safe(gui)
    if raw is None:
        add_log(gui, "Cancelled by user. Aborting.")
        return

    target_name = sanitize_target_name(raw)
    if not target_name:
        add_log(gui, "Target name is empty or invalid after sanitizing. Aborting.")
        return

    project_root = get_project_root_cwd()
    source_dir = os.path.join(project_root, "Source")

    if not os.path.isdir(source_dir):
        add_log(gui, f"Source directory not found, creating: {source_dir}")
        try:
            os.makedirs(source_dir, exist_ok=True)
        except OSError as e:
            add_log(gui, f"Failed to create Source directory: {e}")
            return

    file_name = f"{target_name}.Target.cs"
    file_path = os.path.join(source_dir, file_name)

    project_name = gui.ui.entries["projectname"].get().strip()

    content = _TARGET_TEMPLATE.format(target_name=target_name, project_name=project_name)

    try:
        existed = os.path.isfile(file_path)
        with open(file_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)

        if existed:
            add_log(gui, f"Updated existing file: {file_path}")
        else:
            add_log(gui, f"Created file: {file_path}")

        add_log(gui, "Target File generation completed successfully.")

        generate_project_files(gui)
    except OSError as e:
        add_log(gui, f"Failed to write Target.cs file: {e}")
