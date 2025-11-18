"""Module for functions related to deleting temporary Unreal Engine files."""

import os
import shutil
from ttkbootstrap.dialogs import Messagebox
from log import add_log, clear_log

MAX_NUM_OF_ELEMENETS_TO_DELETE = 6

def delete_temp_files(text_log, project_name):
    """Deletes the temp files
    .vs, Binaries, DerivedDataCache, Intermediate, Saved"""

    current_cwd = os.getcwd()
    current_dir_name = os.path.basename(current_cwd)
    parent_dir_name = os.path.basename(os.path.dirname(current_cwd))
    #Variable is increased by one because we need to include the separator
    len_to_project_root = len(current_dir_name) + len(parent_dir_name) + 1

    project_root_cwd = current_cwd[:-len_to_project_root]
    vs_path = project_root_cwd + ".vs"
    binaries_path = project_root_cwd + "Binaries"
    derived_data_cache_path = project_root_cwd + "DerivedDataCache"
    intermediate_path = project_root_cwd + "Intermediate"
    saved_path = project_root_cwd + "Saved"
    solution_path = project_root_cwd + f"{project_name}.sln"

    clear_log(text_log)

    num_of_elements_deleted = 0
    num_of_elements_deleted += delete_dir(text_log, vs_path)
    num_of_elements_deleted += delete_dir(text_log, binaries_path)
    num_of_elements_deleted += delete_dir(text_log, derived_data_cache_path)
    num_of_elements_deleted += delete_dir(text_log, intermediate_path)
    num_of_elements_deleted += delete_dir(text_log, saved_path)
    num_of_elements_deleted += delete_file(text_log, solution_path)

    if num_of_elements_deleted == 0:
        Messagebox.show_info(title="Info", message="No temp files to delete!")
    elif num_of_elements_deleted == MAX_NUM_OF_ELEMENETS_TO_DELETE:
        Messagebox.show_info(title="Info", message="Temp files have been deleted!")
    else:
        Messagebox.show_info(title="Info", message="Not all Temp files have been deleted!")

def delete_dir(text_log, path):
    """Deletes a directory if it exists."""

    if os.path.exists(path):
        shutil.rmtree(path)
        add_log(text_log, f"The directory {path} has been deleted.")
        return 1

    add_log(text_log, f"The directory {path} does not exist.")
    return 0

def delete_file(text_log, path):
    """Deletes a file if it exists."""

    if os.path.exists(path):
        os.remove(path)
        add_log(text_log, f"The file {path} has been deleted.")
        return 1

    add_log(text_log, f"The file {path} does not exist.")
    return 0
