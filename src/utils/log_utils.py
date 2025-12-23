"""Module for functions related to logging messages."""

def add_log(text_log_or_gui, message: str):
    """
    Prefer passing gui, but keep backward compatibility if you want.
    """
    if hasattr(text_log_or_gui, "post_log"):
        text_log_or_gui.post_log(message)
    else:
        # fallback (main-thread only!)
        text_log = text_log_or_gui
        text_log.config(state="normal")
        text_log.insert("end", message + "\n")
        text_log.see("end")
        text_log.config(state="disabled")

def clear_log(text_log):
    """Clears the log text widget."""

    text_log.config(state="normal")
    text_log.delete("1.0", "end")
    text_log.config(state="disabled")
