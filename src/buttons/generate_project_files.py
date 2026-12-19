"""Module for generating Visual Studio project files."""

import os
import shlex
import subprocess
from src.utils.log_utils import add_log
from src.utils.validation_utils import validate_project, validate_file_entry

def generate_project_files(gui) -> bool:
    """Generates Visual Studio project files for the Unreal Engine project.
    Returns True only if the <ProjectName>.sln file exists afterwards."""

    add_log(gui, "Starting to generate Visual Studio project files.")

    project = validate_project(gui)
    if project is None:
        return False
    project_root, project_name = project

    unreal_version_selector_path = validate_file_entry(gui, "unrealselectorpath",
                                                       "UnrealVersionSelector")
    if unreal_version_selector_path is None:
        return False

    uproject_file = os.path.join(project_root, project_name + ".uproject")
    sln_path = os.path.join(project_root, project_name + ".sln")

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
    except subprocess.CalledProcessError as e:
        add_log(gui, f"Error during project file generation: {e}")
        return False
    except OSError as e:
        add_log(gui, f"Failed to execute the command: {e}")
        return False

    if not os.path.isfile(sln_path):
        add_log(gui, f"Project files generation finished, but {sln_path} was not created.")
        return False

    add_log(gui, "Visual Studio project files generated successfully.")
    return True
