"""Unreal Python Scripts Runner"""

import os
import runpy
import sys
# This script must be run inside Unreal Editor
# pylint: disable=import-error
import unreal

def get_cmd_arg(key: str) -> str | None:
    """Get the values of a command line argument passed to the Unreal Editor."""

    cmd = unreal.SystemLibrary.get_command_line()
    _, _, params = unreal.SystemLibrary.parse_command_line(cmd)

    return params.get(key)

def log(msg):
    """Log the given argument as information in the LogPython category"""

    unreal.log("[NBSTD-UE5-UTILS] " + str(msg))

def log_warn(msg):
    """Log the given argument as a warning in the LogPython category"""

    unreal.log_warning("[NBSTD-UE5-UTILS] " + str(msg))

def log_err(msg):
    """Log the given argument as an error in the LogPython category"""

    unreal.log_error("[NBSTD-UE5-UTILS] " + str(msg))

def load_required_modules(required_modules : list[str]):
    """Ensure the given Unreal modules are loaded."""

    for module in required_modules:
        ensure_module_loaded(module)

def ensure_module_loaded(module_name):
    """Attempts to load an Unreal module; logs if missing."""

    try:
        unreal.load_module(module_name)
        log(f"Loaded module: {module_name}")
    except (RuntimeError, ImportError) as error:
        log_err(f"Failed to load module '{module_name}': {error}")

project_root = get_cmd_arg("ProjectRoot")

# Ensure the repo root is in sys.path for imports.
THIS_DIR = os.path.dirname(os.path.abspath(__file__))
# unreal_python_scripts.py is in: src/buttons/initialize_project_framework/
# so repo root that contains "src" is 3 levels up from this file
REPO_ROOT = os.path.abspath(os.path.join(THIS_DIR, "..", "..", ".."))

if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

runpy.run_path(os.path.join(project_root,
                            "Scripts", 
                            "NoobsbustersUnrealEngine5Utils", 
                            "src", 
                            "buttons", 
                            "initialize_project_framework", 
                            "create_blueprint_classes.py"))

runpy.run_path(os.path.join(project_root,
                            "Scripts",
                            "NoobsbustersUnrealEngine5Utils",
                            "src",
                            "buttons",
                            "initialize_project_framework",
                            "set_project_defaults.py"))
