"""Module for functions related to setting minimal plugins list for Unreal Engine project."""

import os
import json
from log import add_log
from path_utils import get_project_root_cwd

def override_uproject_plugins(gui):
    """Overrides the plugins list in the .uproject file with a minimal set from plugins.json."""

    add_log(gui.text_log, "Operation started.")

    project_root = get_project_root_cwd()

    project_raw = gui.entries.get("projectname")
    project_name = project_raw.get().strip()
    if not project_name:
        add_log(gui.text_log, "Project name is empty.")
        return

    uproject_file = os.path.join(project_root, project_name + ".uproject")

    plugins_json_path = "plugins.json"

    if not os.path.isfile(uproject_file):
        add_log(gui.text_log, f"Project file not found: {uproject_file}")
        return

    if not os.path.isfile(plugins_json_path):
        add_log(gui.text_log, f"plugins.json not found at: {plugins_json_path}")
        return

    try:
        with open(uproject_file, "r", encoding="utf-8") as f:
            uproject_data = json.load(f)

        with open(plugins_json_path, "r", encoding="utf-8") as f:
            plugins_data = json.load(f)

        if not isinstance(plugins_data, list):
            raise ValueError("plugins.json must contain a JSON array of plugin objects.")

        uproject_data["Plugins"] = plugins_data

        with open(uproject_file, "w", encoding="utf-8") as f:
            json.dump(uproject_data, f, indent=4)

    except json.JSONDecodeError as e:
        add_log(gui.text_log, f"Invalid JSON format: {e}")

    else:
        add_log(gui.text_log, "Operation completed.")
