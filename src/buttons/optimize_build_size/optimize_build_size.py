"""Module for updating the DefaultGame.ini file in an Unreal Engine project"""

import os
import shutil
from src.utils.file_utils import backup_file
from src.utils.log_utils import add_log
from src.utils.resource_utils import resource_path
from src.utils.validation_utils import validate_project

def optimize_build_size(gui) -> bool:
    """Sets minimal packaging settings in DefaultGame.ini and copies DefaultPakFileRules.ini"""

    add_log(gui, "Operation - Optimize Build Size - started.")

    project = validate_project(gui)
    if project is None:
        add_log(gui, "Operation - Optimize Build Size - failed.")
        return False
    project_root, project_name = project

    try:
        update_defaultgame_ini(gui, project_root, project_name)
        copy_pak_file_rules(gui, project_root)
    except (IOError, OSError, ValueError) as e:
        add_log(gui, f"Error: {e}")
        add_log(gui, "Operation - Optimize Build Size - failed.")
        return False

    add_log(gui, "Operation - Optimize Build Size - completed.")
    return True

def update_defaultgame_ini(gui, project_root, project_name):
    """Updates DefaultGame.ini to set minimal packaging settings.

    bCookMapsOnly=True cooks only maps and assets they reference, so assets loaded
    dynamically (e.g. by soft path) could be missing in a packaged build. To prevent that,
    the whole /Game/<ProjectName> directory is added to DirectoriesToAlwaysCook."""

    config_dir = os.path.join(project_root, "Config")
    ini_path = os.path.join(config_dir, "DefaultGame.ini")

    if not os.path.exists(ini_path):
        raise FileNotFoundError(f"DefaultGame.ini not found in {config_dir}")

    section_header = "[/Script/UnrealEd.ProjectPackagingSettings]"
    always_cook_setting = f'+DirectoriesToAlwaysCook=(Path="/Game/{project_name}")'
    new_settings = [
        "bSkipEditorContent=True",
        "bCookMapsOnly=True",
        always_cook_setting,
    ]

    with open(ini_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    updated_lines = patch_section(lines, section_header, new_settings,
                                  replaced_keys=("bSkipEditorContent", "bCookMapsOnly"))

    backup_path = backup_file(project_root, ini_path)
    add_log(gui, f"Backup of DefaultGame.ini created: {backup_path}")

    with open(ini_path, "w", encoding="utf-8") as f:
        f.writelines(updated_lines)

    add_log(gui, "Updated DefaultGame.ini successfully!")
    add_log(gui, "WARNING: bCookMapsOnly=True cooks only maps and the assets they reference. "
                 f"/Game/{project_name} was added to DirectoriesToAlwaysCook - add other "
                 "dynamically loaded content directories there as well (Project Settings > "
                 "Packaging > Additional Asset Directories to Cook).")


def patch_section(lines, section_header, new_settings, replaced_keys):
    """Returns ini lines where, inside section_header, lines with replaced_keys and lines
    identical to new_settings are removed and new_settings are appended at the section end
    (the section is created at the end of the file if missing)."""

    updated_lines = []
    in_target_section = False
    section_written = False

    for line in lines:
        if line.strip().startswith("[") and line.strip().endswith("]"):
            if in_target_section and not section_written:
                for setting in new_settings:
                    updated_lines.append(setting + "\n")
                section_written = True
            in_target_section = line.strip() == section_header

            updated_lines.append(line)
            continue

        if in_target_section:
            key = line.split("=")[0].strip()
            if key in replaced_keys or line.strip() in new_settings:
                continue

        updated_lines.append(line)

    # Avoid gluing a new setting to the last line when the file does not end with a newline
    if updated_lines and not updated_lines[-1].endswith("\n"):
        updated_lines[-1] += "\n"

    if not any(section_header in l for l in updated_lines):
        updated_lines.append("\n" + section_header + "\n")
        for setting in new_settings:
            updated_lines.append(setting + "\n")

    elif in_target_section and not section_written:
        for setting in new_settings:
            updated_lines.append(setting + "\n")

    return updated_lines


def copy_pak_file_rules(gui, project_root):
    """Copies DefaultPakFileRules.ini to the project's Config directory
    (an existing file is backed up first)."""

    source_path = resource_path("src", "buttons",
                                "optimize_build_size", "DefaultPakFileRules.ini")
    dest_path = os.path.join(project_root, "Config", "DefaultPakFileRules.ini")

    if not os.path.exists(source_path):
        raise FileNotFoundError("DefaultPakFileRules.ini not found in script directory.")

    backup_path = backup_file(project_root, dest_path)
    if backup_path:
        add_log(gui, f"Existing DefaultPakFileRules.ini backed up to: {backup_path}")

    try:
        shutil.copy(source_path, dest_path)
    except (IOError, OSError) as e:
        raise IOError(f"Failed to copy DefaultPakFileRules.ini: {e}") from e

    add_log(gui, f"Copied DefaultPakFileRules.ini to {dest_path}")
