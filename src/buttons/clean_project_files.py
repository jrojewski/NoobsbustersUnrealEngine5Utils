"""Module for functions related to deleting temporary Unreal Engine files."""

import os
import shutil
from src.utils.dialog_utils import ask_yes_no
from src.utils.log_utils import add_log
from src.utils.validation_utils import validate_project
from src.buttons.generate_project_files import generate_project_files

TEMP_DIR_NAMES = (".vs", "Binaries", "DerivedDataCache", "Intermediate", "Saved")

def clean_project_files(gui, ask_confirmation=False) -> bool:
    """Deletes the temp files .vs, Binaries, DerivedDataCache, Intermediate, Saved
    and <ProjectName>.sln, then regenerates Visual Studio project files.

    ask_confirmation: show a confirmation dialog listing the paths before deleting
    (used when the user clicks the button directly).
    Returns True if cleaning and project files regeneration succeeded."""

    add_log(gui, "Operation - Clean Project Files - started.")

    project = validate_project(gui)
    if project is None:
        add_log(gui, "Operation - Clean Project Files - failed.")
        return False
    project_root, project_name = project

    dir_paths = [os.path.join(project_root, name) for name in TEMP_DIR_NAMES]
    solution_path = os.path.join(project_root, f"{project_name}.sln")

    if ask_confirmation:
        existing = [path for path in dir_paths + [solution_path] if os.path.exists(path)]
        if existing and not ask_yes_no(
                gui,
                "Clean Project Files",
                "The following will be permanently deleted:\n\n"
                + "\n".join(existing)
                + "\n\nVisual Studio project files will be regenerated afterwards. Continue?"):
            add_log(gui, "Cancelled by user. Nothing was deleted.")
            return False

    elements_deleted = []
    for dir_path in dir_paths:
        append_if_not_none(elements_deleted, delete_dir(gui, dir_path))
    append_if_not_none(elements_deleted, delete_file(gui, solution_path))

    if any(isinstance(element, Exception) for element in elements_deleted):
        add_log(gui, "Some temp files could not be deleted due to an error "
                     "(is Unreal Editor or Visual Studio still open?).")
        add_log(gui, "Operation - Clean Project Files - failed.")
        return False

    if len(elements_deleted) == 0:
        add_log(gui, "No temp files to delete!")
    elif len(elements_deleted) == len(dir_paths) + 1:
        add_log(gui, "All Temp files have been deleted!")
    else:
        add_log(gui, "Not all Temp files existed - the existing ones have been deleted.")

    if elements_deleted or not os.path.isfile(solution_path):
        if not generate_project_files(gui):
            add_log(gui, "Operation - Clean Project Files - failed.")
            return False
    else:
        add_log(gui, "Nothing was deleted, so Visual Studio project files will not be regenerated.")

    add_log(gui, "Operation - Clean Project Files - completed.")
    return True

def delete_dir(gui, path):
    """Deletes a directory if it exists."""

    if not os.path.exists(path):
        add_log(gui, f"The directory {path} does not exist.")
        return None

    try:
        shutil.rmtree(path)
    except (PermissionError, OSError) as error:
        add_log(gui, f"Error deleting {path}: {error}")
        return error

    add_log(gui, f"The directory {path} has been deleted.")
    return path

def delete_file(gui, path):
    """Deletes a file if it exists."""

    if not os.path.exists(path):
        add_log(gui, f"The file {path} does not exist.")
        return None

    try:
        os.remove(path)
    except (PermissionError, OSError) as error:
        add_log(gui, f"Error deleting {path}: {error}")
        return error

    add_log(gui, f"The file {path} has been deleted.")
    return path

def append_if_not_none(container, value):
    """Appends value to container(e.g list) if value is not None."""

    if value is not None:
        container.append(value)
