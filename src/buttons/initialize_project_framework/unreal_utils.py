"""Shared Unreal utility functions for scripts run via -ExecutePythonScript."""

# backup_file intentionally duplicates src/utils/file_utils.py: this module is bundled as a
# plain .py file for Unreal's embedded Python, so it does not depend on GUI-side modules.
# pylint: disable=duplicate-code

import os
import shutil
from datetime import datetime

# pylint: disable=import-error
import unreal

# Same location and naming as src/utils/file_utils.py (kept here because this module is
# bundled as a plain .py file for Unreal's embedded Python).
BACKUP_DIR_NAME = ".nbstd_backups"
MAX_BACKUPS_PER_FILE = 5


def backup_file(project_root: str, file_path: str) -> str | None:
    """Copy file_path to <project_root>/.nbstd_backups/<timestamp>_<name> (keeping only the
    MAX_BACKUPS_PER_FILE newest backups of that name); None if the file is missing."""
    if not os.path.isfile(file_path):
        return None
    backup_dir = os.path.join(project_root, BACKUP_DIR_NAME)
    os.makedirs(backup_dir, exist_ok=True)
    file_name = os.path.basename(file_path)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    backup_path = os.path.join(backup_dir, f"{stamp}_{file_name}")
    shutil.copy2(file_path, backup_path)

    suffix = "_" + file_name
    backups = sorted(name for name in os.listdir(backup_dir)
                     if name.endswith(suffix) and name[:len(name) - len(suffix)]
                     .replace("-", "").isdigit())
    for old_backup in backups[:-MAX_BACKUPS_PER_FILE]:
        try:
            os.remove(os.path.join(backup_dir, old_backup))
        except OSError:
            pass
    return backup_path


def get_cmd_arg(key: str) -> str | None:
    """Get the value of a named command line argument passed to Unreal Editor
    (surrounding quotes, used for paths with spaces, are removed)."""
    cmd = unreal.SystemLibrary.get_command_line()
    _, _, params = unreal.SystemLibrary.parse_command_line(cmd)
    value = params.get(key)
    return value.strip('"') if isinstance(value, str) else value


def log(msg):
    """Log as information in the LogPython category."""
    unreal.log("[NBSTD-UE5-UTILS] " + str(msg))


def log_warn(msg):
    """Log as warning in the LogPython category."""
    unreal.log_warning("[NBSTD-UE5-UTILS] " + str(msg))


def log_err(msg):
    """Log as error in the LogPython category."""
    unreal.log_error("[NBSTD-UE5-UTILS] " + str(msg))


def ensure_module_loaded(module_name):
    """Attempt to load an Unreal module; log if missing."""
    try:
        unreal.load_module(module_name)
        log(f"Loaded module: {module_name}")
    except (RuntimeError, ImportError) as error:
        log_err(f"Failed to load module '{module_name}': {error}")


def load_required_modules(required_modules: list[str]):
    """Ensure the given Unreal modules are loaded."""
    for module in required_modules:
        ensure_module_loaded(module)
