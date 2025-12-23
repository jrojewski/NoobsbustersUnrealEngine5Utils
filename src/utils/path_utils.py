"""Module for functions related to path utilities."""

import os

def get_project_root_cwd():
    """Returns the project root current working directory."""

    current_cwd = os.getcwd()
    current_dir_name = os.path.basename(current_cwd)
    parent_dir_name = os.path.basename(os.path.dirname(current_cwd))
    #Variable is increased by one because we need to include the separator
    len_to_project_root = len(current_dir_name) + len(parent_dir_name) + 1

    project_root_cwd = current_cwd[:-len_to_project_root]
    return project_root_cwd

def get_initialize_project_framework_path():
    """Returns the path to the initialize_project_framework directory."""

    return os.path.join(get_project_root_cwd(),
                        "Scripts",
                        "NoobsbustersUnrealEngine5Utils",
                        "src",
                        "buttons",
                        "initialize_project_framework")
