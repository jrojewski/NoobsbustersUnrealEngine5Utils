"""Module for generating Visual Studio project files."""

import os
import shlex
import subprocess
from path_utils import get_project_root_cwd
from log import add_log

def generate_project_files(gui):
    """Generates Visual Studio project files for the Unreal Engine project."""

    add_log(gui.text_log, "Starting to generate Visual Studio project files.")

    selector_raw = gui.entries.get("unrealselectorpath")
    project_raw = gui.entries.get("projectname")

    if selector_raw is None or project_raw is None:
        add_log(gui.text_log, "Missing required GUI fields. Aborting.")
        return

    unreal_version_selector_path = selector_raw.get().strip()
    project_name = project_raw.get().strip()

    if not unreal_version_selector_path:
        add_log(gui.text_log, "UnrealVersionSelector.exe path is empty.")
        return

    if not project_name:
        add_log(gui.text_log, "Project name is empty.")
        return

    if not os.path.isfile(unreal_version_selector_path):
        add_log(gui.text_log, f"UnrealVersionSelector not found: {unreal_version_selector_path}")
        return

    project_root = get_project_root_cwd()
    uproject_file = os.path.join(project_root, project_name + ".uproject")

    if not os.path.isfile(uproject_file):
        add_log(gui.text_log, f".uproject file not found: {uproject_file}")
        return

    command = [
        unreal_version_selector_path,
        "/projectfiles",
        uproject_file
    ]

    safe_command_str = " ".join(shlex.quote(arg) for arg in command)
    add_log(gui.text_log, f"Running command: {safe_command_str}")

    try:
        subprocess.run(command, check=True)
        add_log(gui.text_log, "Visual Studio project files generated successfully.")
    except subprocess.CalledProcessError as e:
        add_log(gui.text_log, f"Error during project file generation: {e}")
    except OSError as e:
        add_log(gui.text_log, f"Failed to execute the command: {e}")
