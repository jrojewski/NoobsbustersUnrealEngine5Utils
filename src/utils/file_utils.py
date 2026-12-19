"""Module for safe file operations (backups before modifications)."""

import os
import shutil
from datetime import datetime

BACKUP_DIR_NAME = ".nbstd_backups"
MAX_BACKUPS_PER_FILE = 5


def backup_file(project_root: str, file_path: str) -> str | None:
    """
    Copies file_path to <project_root>/.nbstd_backups/<timestamp>_<file name>
    and keeps only the MAX_BACKUPS_PER_FILE newest backups of that file name.

    Returns the backup path, or None if the source file does not exist.
    Raises OSError if the copy fails, so callers can abort before modifying the file.
    """

    if not os.path.isfile(file_path):
        return None

    backup_dir = os.path.join(project_root, BACKUP_DIR_NAME)
    os.makedirs(backup_dir, exist_ok=True)

    file_name = os.path.basename(file_path)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    backup_path = os.path.join(backup_dir, f"{stamp}_{file_name}")
    shutil.copy2(file_path, backup_path)

    prune_backups(backup_dir, file_name)

    return backup_path


def prune_backups(backup_dir: str, file_name: str):
    """Deletes the oldest backups of file_name above MAX_BACKUPS_PER_FILE.
    Backup names start with a sortable timestamp, so name order == age order."""

    suffix = "_" + file_name
    backups = sorted(name for name in os.listdir(backup_dir)
                     if name.endswith(suffix) and name[:len(name) - len(suffix)]
                     .replace("-", "").isdigit())

    for old_backup in backups[:-MAX_BACKUPS_PER_FILE]:
        try:
            os.remove(os.path.join(backup_dir, old_backup))
        except OSError:
            pass
