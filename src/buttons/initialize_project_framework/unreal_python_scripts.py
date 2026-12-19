"""Unreal Python Scripts Runner

Runs the Unreal-side scripts in order and always closes the editor afterwards,
so the UnrealEditor-Cmd process started by the tool never stays open (or hangs).
"""

# The sys.path setup below must run before importing src.* modules.
# pylint: disable=wrong-import-position

import os
import runpy
import sys
import traceback

# Ensure repo root is in sys.path before any src.* imports.
# This file lives at src/buttons/initialize_project_framework/, so root is 3 levels up.
THIS_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(THIS_DIR, "..", "..", ".."))

if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

# This script must be run inside Unreal Editor
# pylint: disable=import-error
import unreal

from src.buttons.initialize_project_framework.unreal_utils import log, log_err

SCRIPTS = ("create_blueprint_classes.py", "set_project_defaults.py")

try:
    for script_name in SCRIPTS:
        runpy.run_path(os.path.join(THIS_DIR, script_name))
except Exception:  # pylint: disable=broad-exception-caught
    # Reported as LogPython: Error lines, which the tool treats as a failure.
    log_err(f"Unhandled exception while running {script_name}:\n{traceback.format_exc()}")
finally:
    log("Closing Unreal Editor.")
    unreal.SystemLibrary.quit_editor()
