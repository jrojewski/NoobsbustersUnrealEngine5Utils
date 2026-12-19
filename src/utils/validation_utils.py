"""Module for validating GUI inputs before running an operation."""

import os
import re

from src.utils.log_utils import add_log
from src.utils.path_utils import get_project_root

_CPP_IDENTIFIER = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def get_entry_value(gui, name: str) -> str:
    """Returns the stripped value of a GUI entry, or an empty string if it is missing."""

    entry = gui.ui.entries.get(name)
    return entry.get().strip() if entry is not None else ""


def validate_project(gui) -> tuple[str, str] | None:
    """
    Checks that <ProjectDir>/<ProjectName>.uproject exists.

    Returns (project_root, project_name), or None after logging the reason.
    Every operation must call this before touching any project file.
    """

    project_name = get_entry_value(gui, "projectname")
    if not project_name:
        add_log(gui, "Project name is empty. Aborting.")
        return None

    if not _CPP_IDENTIFIER.match(project_name):
        add_log(gui, f"Project name '{project_name}' is not a valid Unreal project name "
                     "(letters, digits and underscores only). Aborting.")
        return None

    project_root = get_project_root()
    uproject_file = os.path.join(project_root, project_name + ".uproject")

    if not os.path.isfile(uproject_file):
        add_log(gui, f"Project file not found: {uproject_file}")
        add_log(gui, "The tool must be placed in <ProjectDir>/Scripts/<ToolFolder>/ and "
                     "Project name must match the .uproject file name. Aborting.")
        return None

    return project_root, project_name


def validate_prefix(gui) -> str | None:
    """Returns the class prefix if it is a non-empty C++ identifier, otherwise None."""

    prefix = get_entry_value(gui, "prefix")
    if not _CPP_IDENTIFIER.match(prefix):
        add_log(gui, f"Prefix '{prefix}' is invalid. It must be non-empty and contain only "
                     "letters, digits and underscores (not starting with a digit). Aborting.")
        return None

    return prefix


def validate_file_entry(gui, name: str, label: str) -> str | None:
    """Returns the path from a GUI entry if it points to an existing file, otherwise None."""

    path = get_entry_value(gui, name)
    if not path:
        add_log(gui, f"{label} path is empty. Aborting.")
        return None

    if not os.path.isfile(path):
        add_log(gui, f"{label} not found: {path}. Aborting.")
        return None

    return path
