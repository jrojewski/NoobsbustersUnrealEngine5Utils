"""Module for functions related to setting minimal plugins list for Unreal Engine project."""

import os
import json
from src.utils.dialog_utils import ask_yes_no
from src.utils.file_utils import backup_file
from src.utils.log_utils import add_log
from src.utils.resource_utils import resource_path
from src.utils.validation_utils import validate_project

# Plugins required by Initialize Project Framework (Python scripts run inside Unreal Editor).
# They are always kept enabled, regardless of plugins.json.
REQUIRED_PLUGINS = ("PythonScriptPlugin", "EditorScriptingUtilities")

def configure_essential_plugins(gui) -> bool:
    """Merges plugins.json into the Plugins list of the .uproject file.

    - plugins listed in plugins.json are added or updated (disabled),
    - plugins already in the .uproject and not listed in plugins.json are kept untouched,
    - REQUIRED_PLUGINS are always enabled,
    - a backup of the .uproject is created before writing."""

    add_log(gui, "Operation - Configure Essential Plugins - started.")

    project = validate_project(gui)
    if project is None:
        add_log(gui, "Operation - Configure Essential Plugins - failed.")
        return False
    project_root, project_name = project

    uproject_file = os.path.join(project_root, project_name + ".uproject")

    plugins_json_path = resource_path("src", "buttons",
                                         "configure_essential_plugins", "plugins.json")

    if not os.path.isfile(plugins_json_path):
        add_log(gui, f"plugins.json not found at: {plugins_json_path}")
        add_log(gui, "Operation - Configure Essential Plugins - failed.")
        return False

    try:
        with open(uproject_file, "r", encoding="utf-8") as f:
            uproject_data = json.load(f)

        with open(plugins_json_path, "r", encoding="utf-8") as f:
            plugins_data = json.load(f)

        if not isinstance(plugins_data, list):
            raise ValueError("plugins.json must contain a JSON array of plugin objects.")

        existing_plugins = uproject_data.get("Plugins", [])
        if not isinstance(existing_plugins, list):
            raise ValueError("'Plugins' in the .uproject file is not a JSON array.")

        newly_disabled = find_enabled_plugins_to_disable(existing_plugins, plugins_data)
        if not confirm_configuration(gui, len(plugins_data), newly_disabled):
            add_log(gui, "Cancelled by user. The .uproject file was not modified.")
            return False

        uproject_data["Plugins"] = merge_plugins(gui, existing_plugins, plugins_data)

        backup_path = backup_file(project_root, uproject_file)
        add_log(gui, f"Backup of the .uproject file created: {backup_path}")

        with open(uproject_file, "w", encoding="utf-8") as f:
            json.dump(uproject_data, f, indent="\t", ensure_ascii=False)
            f.write("\n")

    except (OSError, ValueError) as e:
        add_log(gui, f"Error: {e}")
        add_log(gui, "Operation - Configure Essential Plugins - failed.")
        return False

    add_log(gui, "Operation - Configure Essential Plugins - completed.")
    return True

def find_enabled_plugins_to_disable(existing_plugins: list, plugins_to_apply: list) -> list:
    """Returns names of plugins explicitly enabled in the .uproject that plugins.json disables."""

    enabled = {
        str(plugin.get("Name", "")).lower()
        for plugin in existing_plugins
        if isinstance(plugin, dict) and plugin.get("Enabled") is True
    }
    required = {name.lower() for name in REQUIRED_PLUGINS}

    return [
        plugin["Name"] for plugin in plugins_to_apply
        if isinstance(plugin, dict) and "Name" in plugin
        and plugin.get("Enabled") is False
        and plugin["Name"].lower() in enabled
        and plugin["Name"].lower() not in required
    ]

def confirm_configuration(gui, plugins_count: int, newly_disabled: list) -> bool:
    """Informs that the operation is meant for a fresh project and asks for confirmation."""

    message = (
        "Configure Essential Plugins is intended for a FRESH project, "
        "right after it was created.\n\n"
        f"It disables {plugins_count} plugins listed in plugins.json "
        "(platform, IDE, source control, media, online and other optional plugins). "
        "Plugins not on the list are kept, and PythonScriptPlugin and "
        "EditorScriptingUtilities are always kept enabled.\n\n"
        "If the project already uses any of these plugins (content, Blueprints "
        "or C++ modules), it may fail to load or compile.\n"
    )
    if newly_disabled:
        message += ("\nPlugins currently ENABLED in your .uproject that will be DISABLED:\n"
                    + "\n".join(f"  - {name}" for name in newly_disabled) + "\n")
    message += "\nA backup of the .uproject file will be created. Continue?"

    return ask_yes_no(gui, "Configure Essential Plugins", message)

def merge_plugins(gui, existing_plugins: list, plugins_to_apply: list) -> list:
    """Returns the merged plugin list (existing order preserved, new entries appended)."""

    merged = [dict(plugin) for plugin in existing_plugins]
    index_by_name = {
        str(plugin.get("Name", "")).lower(): i for i, plugin in enumerate(merged)
    }

    added, updated = 0, 0
    for plugin in plugins_to_apply:
        if not isinstance(plugin, dict) or "Name" not in plugin:
            raise ValueError(f"Invalid plugin entry in plugins.json: {plugin}")

        key = plugin["Name"].lower()
        if key in index_by_name:
            merged[index_by_name[key]].update(plugin)
            updated += 1
        else:
            index_by_name[key] = len(merged)
            merged.append(dict(plugin))
            added += 1

    for name in REQUIRED_PLUGINS:
        key = name.lower()
        if key in index_by_name:
            merged[index_by_name[key]]["Enabled"] = True
        else:
            index_by_name[key] = len(merged)
            merged.append({"Name": name, "Enabled": True})
        add_log(gui, f"Required plugin kept enabled: {name}")

    add_log(gui, f"Plugins added: {added}, updated: {updated}, "
                 f"kept untouched: {len(existing_plugins) - updated}.")
    return merged
