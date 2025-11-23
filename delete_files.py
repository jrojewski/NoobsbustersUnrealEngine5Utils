"""Module for functions related to deleting temporary Unreal Engine files."""

import os
import shutil
from ttkbootstrap.dialogs import Messagebox
from log import add_log, clear_log
from path_utils import get_project_root_cwd
from generate_project_files import generate_project_files

MAX_NUM_OF_ELEMENETS_TO_DELETE = 6

def delete_temp_files(gui, project_name):
    """Deletes the temp files
    .vs, Binaries, DerivedDataCache, Intermediate, Saved"""

    add_log(gui.text_log, "Operation started.")

    project_root_cwd = get_project_root_cwd()
    vs_path = project_root_cwd + ".vs"
    binaries_path = project_root_cwd + "Binaries"
    derived_data_cache_path = project_root_cwd + "DerivedDataCache"
    intermediate_path = project_root_cwd + "Intermediate"
    saved_path = project_root_cwd + "Saved"
    solution_path = project_root_cwd + f"{project_name}.sln"

    clear_log(gui.text_log)

    elements_deleted = []
    append_if_not_none(elements_deleted, delete_dir(gui.text_log, vs_path))
    append_if_not_none(elements_deleted, delete_dir(gui.text_log, binaries_path))
    append_if_not_none(elements_deleted, delete_dir(gui.text_log, derived_data_cache_path))
    append_if_not_none(elements_deleted, delete_dir(gui.text_log, intermediate_path))
    append_if_not_none(elements_deleted, delete_dir(gui.text_log, saved_path))
    append_if_not_none(elements_deleted, delete_file(gui.text_log, solution_path))

    has_exception = any(isinstance(x, Exception) for x in elements_deleted)

    if has_exception:
        add_log(gui.text_log, "Some temp files could not be deleted due to an error.")
    elif len(elements_deleted) == 0:
        add_log(gui.text_log, "No temp files were deleted, " \
        "so Visual Studio project files will not be regenerated.")
    else:
        generate_project_files(gui)

    if len(elements_deleted) == 0:
        Messagebox.show_info(title="Info", message="No temp files to delete!")
    elif len(elements_deleted) == MAX_NUM_OF_ELEMENETS_TO_DELETE:
        Messagebox.show_info(title="Info", message="All Temp files have been deleted!")
    else:
        Messagebox.show_info(title="Info", message="Not all Temp files have been deleted!")

    add_log(gui.text_log, "Operation completed.")

def delete_dir(text_log, path):
    """Deletes a directory if it exists."""

    if not os.path.exists(path):
        add_log(text_log, f"The directory {path} does not exist.")
        return None

    try:
        shutil.rmtree(path)
    except (PermissionError, OSError) as e:
        add_log(text_log, f"Error deleting {path}: {e}")
        return e

    add_log(text_log, f"The directory {path} has been deleted.")
    return path

def delete_file(text_log, path):
    """Deletes a file if it exists."""

    if not os.path.exists(path):
        add_log(text_log, f"The file {path} does not exist.")
        return None

    try:
        os.remove(path)
    except (PermissionError, OSError) as e:
        add_log(text_log, f"Error deleting {path}: {e}")
        return e

    add_log(text_log, f"The file {path} has been deleted.")
    return path

def append_if_not_none(container, value):
    """Appends value to container(e.g list) if value is not None."""

    if value is not None:
        container.append(value)
