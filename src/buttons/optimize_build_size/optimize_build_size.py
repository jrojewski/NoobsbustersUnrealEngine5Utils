"""Module for updating the DefaultGame.ini file in an Unreal Engine project"""

import os
import shutil
from src.utils.log_utils import add_log
from src.utils.path_utils import get_project_root_cwd
from src.utils.resource_utils import resource_path

def optimize_build_size(gui):
    """Sets minimal packaging settings in DefaultGame.ini and copies DefaultPakFileRules.ini"""

    add_log(gui, "Operation - Optimize Build Size - started.")

    try:
        update_defaultgame_ini(gui)
        copy_pak_file_rules(gui)
    except (IOError, OSError, ValueError) as e:
        add_log(gui, f"Error: {e}")
    else:
        add_log(gui, "Operation - Optimize Build Size - completed.")

def update_defaultgame_ini(gui):
    """Updates DefaultGame.ini to set minimal packaging settings"""

    project_root = get_project_root_cwd()
    config_dir = os.path.join(project_root, "Config")
    ini_path = os.path.join(config_dir, "DefaultGame.ini")

    if not os.path.exists(ini_path):
        raise FileNotFoundError(f"DefaultGame.ini not found in {config_dir}")

    section_header = "[/Script/UnrealEd.ProjectPackagingSettings]"
    new_settings = [
        "bSkipEditorContent=True",
        "bCookMapsOnly=True"
    ]

    with open(ini_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    updated_lines = []
    in_target_section = False
    section_written = False

    i = 0
    while i < len(lines):
        line = lines[i]

        if line.strip().startswith("[") and line.strip().endswith("]"):
            if in_target_section and not section_written:
                for setting in new_settings:
                    updated_lines.append(setting + "\n")
                section_written = True
            in_target_section = line.strip() == section_header

            updated_lines.append(line)
            i += 1
            continue

        if in_target_section:
            key = line.split("=")[0].strip()
            if key in ["bSkipEditorContent", "bCookMapsOnly"]:
                i += 1
                continue

        updated_lines.append(line)
        i += 1

    if not any(section_header in l for l in updated_lines):
        updated_lines.append("\n" + section_header + "\n")
        for setting in new_settings:
            updated_lines.append(setting + "\n")

    elif in_target_section and not section_written:
        for setting in new_settings:
            updated_lines.append(setting + "\n")

    with open(ini_path, "w", encoding="utf-8") as f:
        f.writelines(updated_lines)

    add_log(gui, "Updated DefaultGame.ini successfully!")


def copy_pak_file_rules(gui):
    """Copies DefaultPakFileRules.ini to the project's Config directory"""

    project_root = get_project_root_cwd()

    source_path = resource_path("src", "buttons",
                                "optimize_build_size", "DefaultPakFileRules.ini")
    dest_path = os.path.join(project_root, "Config", "DefaultPakFileRules.ini")

    if not os.path.exists(source_path):
        raise FileNotFoundError("DefaultPakFileRules.ini not found in script directory.")

    try:
        shutil.copy(source_path, dest_path)
    except (IOError, OSError) as e:
        raise IOError(f"Failed to copy DefaultPakFileRules.ini: {e}") from e

    add_log(gui, f"Copied DefaultPakFileRules.ini to {dest_path}")
