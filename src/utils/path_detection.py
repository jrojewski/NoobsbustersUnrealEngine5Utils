"""Module for auto-detecting paths to external tools (Unreal Engine, vswhere)."""

import glob
import json
import os
import re
import shutil
# Windows-only module (the tool supports Windows only); missing on Linux CI runners
import winreg  # pylint: disable=import-error

from src.utils.path_utils import get_project_root


EDITOR_CMD_RELATIVE = os.path.join("Engine", "Binaries", "Win64", "UnrealEditor-Cmd.exe")
VERSION_SELECTOR_RELATIVE = os.path.join("Engine", "Binaries", "Win64",
                                         "UnrealVersionSelector.exe")


def _existing_file(path):
    """Returns the normalized path if it points to an existing file, otherwise None."""

    if path and os.path.isfile(path):
        return os.path.normpath(path)
    return None

def _read_registry_value(root, key_path, value_name=""):
    """Reads a single registry value. Returns None if the key or value does not exist."""

    for view in (winreg.KEY_WOW64_64KEY, winreg.KEY_WOW64_32KEY):
        try:
            with winreg.OpenKey(root, key_path, 0, winreg.KEY_READ | view) as key:
                value, _ = winreg.QueryValueEx(key, value_name)
                return value
        except OSError:
            continue
    return None

def _enum_registry_subkeys(root, key_path):
    """Returns the names of subkeys of the given registry key (empty list if missing)."""

    for view in (winreg.KEY_WOW64_64KEY, winreg.KEY_WOW64_32KEY):
        try:
            with winreg.OpenKey(root, key_path, 0, winreg.KEY_READ | view) as key:
                names = []
                index = 0
                while True:
                    try:
                        names.append(winreg.EnumKey(key, index))
                    except OSError:
                        return names
                    index += 1
        except OSError:
            continue
    return []

def _enum_registry_values(root, key_path):
    """Returns {name: value} of the given registry key (empty dict if missing)."""

    try:
        with winreg.OpenKey(root, key_path, 0, winreg.KEY_READ) as key:
            values = {}
            index = 0
            while True:
                try:
                    name, value, _ = winreg.EnumValue(key, index)
                except OSError:
                    return values
                values[name] = value
                index += 1
    except OSError:
        return {}

def _version_key(version: str):
    """Sort key for engine versions like '5.4' (non-numeric versions sort first)."""

    parts = re.findall(r"\d+", version)
    return tuple(int(part) for part in parts) if parts else (0,)


def detect_vswhere():
    """Returns the path to vswhere.exe or None."""

    for env in ("ProgramFiles(x86)", "ProgramFiles"):
        base = os.environ.get(env)
        if base:
            found = _existing_file(os.path.join(base, "Microsoft Visual Studio", "Installer",
                                                "vswhere.exe"))
            if found:
                return found
    return _existing_file(shutil.which("vswhere"))

def detect_unreal_version_selector():
    """Returns the path to UnrealVersionSelector.exe or None."""

    command = _read_registry_value(winreg.HKEY_CLASSES_ROOT,
                                   r"Unreal.ProjectFile\shell\open\command")
    if command:
        match = re.match(r'\s*"([^"]+)"', command) or re.match(r"\s*(\S+)", command)
        if match:
            found = _existing_file(match.group(1))
            if found:
                return found

    for env in ("ProgramFiles(x86)", "ProgramFiles"):
        base = os.environ.get(env)
        if base:
            found = _existing_file(os.path.join(base, "Epic Games", "Launcher",
                                                VERSION_SELECTOR_RELATIVE))
            if found:
                return found

    for engine_dir in get_installed_engines().values():
        found = _existing_file(os.path.join(engine_dir, VERSION_SELECTOR_RELATIVE))
        if found:
            return found
    return None

def get_installed_engines():
    """Returns {engine association: engine root directory} for all engines found.

    Launcher installs are keyed by version (e.g. '5.4'),
    source builds by their GUID (as written in EngineAssociation)."""

    engines = {}

    launcher_dat = os.path.join(os.environ.get("ProgramData", r"C:\ProgramData"),
                                "Epic", "UnrealEngineLauncher", "LauncherInstalled.dat")
    try:
        with open(launcher_dat, "r", encoding="utf-8") as file:
            for item in json.load(file).get("InstallationList", []):
                name = item.get("AppName", "")
                location = item.get("InstallLocation", "")
                match = re.fullmatch(r"UE_(\d+\.\d+)", name)
                if match and location:
                    engines[match.group(1)] = location
    except (OSError, ValueError, AttributeError):
        pass

    engines_key = r"SOFTWARE\EpicGames\Unreal Engine"
    for version in _enum_registry_subkeys(winreg.HKEY_LOCAL_MACHINE, engines_key):
        location = _read_registry_value(winreg.HKEY_LOCAL_MACHINE,
                                        engines_key + "\\" + version, "InstalledDirectory")
        if location:
            engines.setdefault(version, location)

    builds = _enum_registry_values(winreg.HKEY_CURRENT_USER,
                                   r"SOFTWARE\Epic Games\Unreal Engine\Builds")
    for association, location in builds.items():
        if isinstance(location, str) and location:
            engines.setdefault(association, location)

    return {association: location for association, location in engines.items()
            if _existing_file(os.path.join(location, EDITOR_CMD_RELATIVE))}

def get_project_engine_association(project_name: str = ""):
    """Returns EngineAssociation of the project's .uproject file, or None."""

    project_root = get_project_root()
    candidates = []
    if project_name:
        candidates.append(os.path.join(project_root, project_name + ".uproject"))
    candidates.extend(glob.glob(os.path.join(project_root, "*.uproject")))

    for uproject in candidates:
        try:
            with open(uproject, "r", encoding="utf-8") as file:
                association = json.load(file).get("EngineAssociation")
            if association:
                return association
        except (OSError, ValueError, AttributeError):
            continue
    return None

def detect_unreal_editor_cmd(project_name: str = ""):
    """Returns the path to UnrealEditor-Cmd.exe matching the project's engine, or None.

    If the project's engine is not found, the newest installed UE5 engine is used."""

    engines = get_installed_engines()
    if not engines:
        return None

    association = get_project_engine_association(project_name)
    if association:
        for key, location in engines.items():
            if key.strip("{}").lower() == association.strip("{}").lower():
                return _existing_file(os.path.join(location, EDITOR_CMD_RELATIVE))

    ue5_versions = [key for key in engines if re.fullmatch(r"5\.\d+", key)]
    if not ue5_versions:
        return None
    newest = max(ue5_versions, key=_version_key)
    return _existing_file(os.path.join(engines[newest], EDITOR_CMD_RELATIVE))

def detect_tool_paths(project_name: str = ""):
    """Returns {entry name: detected path or None} for all tool path entries."""

    return {
        "unrealeditorcmdpath": detect_unreal_editor_cmd(project_name),
        "unrealselectorpath": detect_unreal_version_selector(),
        "vswherepath": detect_vswhere(),
    }
