"""Module for generating Visual Studio project files."""

import os
import shlex
import subprocess
from src.utils.path_utils import get_project_root_cwd
from src.utils.log_utils import add_log

def generate_project_files(gui):
    """Generates Visual Studio project files for the Unreal Engine project."""

    add_log(gui, "Starting to generate Visual Studio project files.")

    selector_raw = gui.ui.entries.get("unrealselectorpath")
    project_raw = gui.ui.entries.get("projectname")

    if selector_raw is None or project_raw is None:
        add_log(gui, "Missing required GUI fields. Aborting.")
        return

    unreal_version_selector_path = selector_raw.get().strip()
    project_name = project_raw.get().strip()

    if not unreal_version_selector_path:
        add_log(gui, "UnrealVersionSelector.exe path is empty.")
        return

    if not project_name:
        add_log(gui, "Project name is empty.")
        return

    if not os.path.isfile(unreal_version_selector_path):
        add_log(gui, f"UnrealVersionSelector not found: {unreal_version_selector_path}")
        return

    project_root = get_project_root_cwd()
    uproject_file = os.path.join(project_root, project_name + ".uproject")

    if not os.path.isfile(uproject_file):
        add_log(gui, f".uproject file not found: {uproject_file}")
        return

    command = [
        unreal_version_selector_path,
        "/projectfiles",
        uproject_file
    ]

    safe_command_str = " ".join(shlex.quote(arg) for arg in command)
    add_log(gui, f"Running command: {safe_command_str}")
    add_log(gui, "This may take a while...")

    try:
        subprocess.run(command, check=True)
        add_log(gui, "Visual Studio project files generated successfully.")
    except subprocess.CalledProcessError as e:
        add_log(gui, f"Error during project file generation: {e}")
    except OSError as e:
        add_log(gui, f"Failed to execute the command: {e}")
