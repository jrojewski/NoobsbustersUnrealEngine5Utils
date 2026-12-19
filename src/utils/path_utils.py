"""Module for functions related to path utilities."""

import os

from src.utils.resource_utils import get_base_path, resource_path


def get_project_root():
    """Returns the Unreal project directory (without a trailing separator).

    The tool always lives two levels below the project directory:
        Frozen: <ProjectDir>/Scripts/<ToolFolder>/NoobsbustersUE5Utils.exe
        Source: <ProjectDir>/Scripts/<RepoFolder>/src/...
    The result is based on the tool location, not on the current working directory,
    so launching it from a shortcut or a terminal does not change the target project.
    """

    return os.path.dirname(os.path.dirname(get_base_path()))

def get_initialize_project_framework_path():
    """Returns the path to the initialize_project_framework directory."""

    return resource_path("src", "buttons", "initialize_project_framework")
