"""Module for showing Tk dialogs safely from worker threads."""

import threading
from tkinter import messagebox


def run_on_ui_thread(gui, func):
    """Runs func() on the Tk main thread and returns its result (blocks the caller)."""

    if threading.current_thread() is threading.main_thread():
        return func()

    done = threading.Event()
    out = {"value": None}

    def runner():
        try:
            out["value"] = func()
        finally:
            done.set()

    gui.window.after(0, runner)
    done.wait()
    return out["value"]


def ask_yes_no(gui, title: str, message: str) -> bool:
    """Shows a Yes/No dialog on the UI thread. Returns True only if the user clicked Yes."""

    return bool(run_on_ui_thread(
        gui,
        lambda: messagebox.askyesno(title, message, parent=gui.window)
    ))
