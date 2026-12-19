"""Module for initializing the Unreal Engine project framework."""

import os
import re
import json
import tempfile
from src.buttons.clean_project_files import clean_project_files
from src.buttons.configure_essential_plugins.configure_essential_plugins import REQUIRED_PLUGINS
from src.utils.build_utils import rebuild_solution, run_and_stream
from src.utils.file_utils import backup_file
from src.utils.log_utils import add_log
from src.utils.path_utils import get_project_root, get_initialize_project_framework_path
from src.utils.validation_utils import validate_project, validate_prefix, validate_file_entry

UNREAL_LOG_TAG = "[NBSTD-UE5-UTILS]"

# Logged by the Unreal-side scripts when they finish. If they are missing in the editor
# output, the scripts did not run (e.g. Python plugin disabled) even if the exit code is 0.
UNREAL_COMPLETION_MARKERS = (
    "Operation - Create Blueprint Classes - completed.",
    "Operation - Set Project Defaults - completed.",
)

def initialize(gui) -> bool:
    """Initializes the project framework by creating Core directories and class files.
    Every step must succeed before the next one starts. Returns True on success."""

    add_log(gui, "Operation - Initialize Project Framework - started.")

    inputs = validate_initialize_inputs(gui)
    if inputs is None:
        return fail(gui, "input / project / engine validation")
    project, prefix, unrealeditorcmdpath = inputs
    project_root, project_name = project

    add_log(gui, "NOTE: Initialize runs Clean Project Files (deletes .vs, Binaries, "
                 "DerivedDataCache, Intermediate, Saved and the .sln) and a full Rebuild. "
                 "Unreal Editor and Visual Studio must be closed.")

    try:
        create_core_dir(gui)
        u_classes, a_classes = create_classes(gui)
    except OSError as error:
        add_log(gui, f"Error: {error}")
        return fail(gui, "creating C++ classes")

    if gui.ui.checkbuttons["publicprivate"].get_state() == 0:
        apply_build_cs_include_fix(gui)

    if not clean_project_files(gui):
        return fail(gui, "cleaning project files / generating Visual Studio project files")

    sln_path = os.path.join(project_root, f"{project_name}.sln")
    if not rebuild_solution(gui, sln_path):
        return fail(gui, "rebuilding the solution")

    if not run_unreal_scripts(gui, unrealeditorcmdpath, project, prefix, u_classes + a_classes):
        return fail(gui, "running Unreal Python scripts (Blueprints / project defaults)")

    add_log(gui, "Operation - Initialize Project Framework - completed.")
    return True

def fail(gui, step: str) -> bool:
    """Logs which step failed and returns False."""

    add_log(gui, f"Operation - Initialize Project Framework - failed at step: {step}.")
    return False

def validate_initialize_inputs(gui):
    """Validates all GUI inputs, the .uproject and the engine version before any change.
    Returns (project, prefix, unrealeditorcmdpath) or None (reasons are logged)."""

    project = validate_project(gui)
    prefix = validate_prefix(gui)
    unrealeditorcmdpath = validate_file_entry(gui, "unrealeditorcmdpath", "UnrealEditor-Cmd")
    unrealselectorpath = validate_file_entry(gui, "unrealselectorpath", "UnrealVersionSelector")
    vswherepath = validate_file_entry(gui, "vswherepath", "vswhere")

    if None in (project, prefix, unrealeditorcmdpath, unrealselectorpath, vswherepath):
        return None

    if not validate_uproject_for_initialize(gui, project, unrealeditorcmdpath):
        return None

    return project, prefix, unrealeditorcmdpath

def validate_uproject_for_initialize(gui, project, unrealeditorcmdpath) -> bool:
    """Checks (before any change) that required plugins are enabled in the .uproject
    and that UnrealEditor-Cmd belongs to the engine version the project is associated with."""

    project_root, project_name = project
    uproject_file = os.path.join(project_root, project_name + ".uproject")

    try:
        with open(uproject_file, "r", encoding="utf-8") as file:
            uproject_data = json.load(file)
    except (OSError, ValueError) as error:
        add_log(gui, f"Cannot read {uproject_file}: {error}")
        return False

    enabled = {
        str(plugin.get("Name", "")).lower()
        for plugin in uproject_data.get("Plugins", [])
        if isinstance(plugin, dict) and plugin.get("Enabled") is True
    }
    missing = [name for name in REQUIRED_PLUGINS if name.lower() not in enabled]
    if missing:
        add_log(gui, "Required plugins are not enabled in the .uproject: " + ", ".join(missing))
        add_log(gui, "Enable them in Unreal Editor (Edit > Plugins) or use "
                     "Configure Essential Plugins, then run Initialize again.")
        return False

    return validate_engine_version(gui, str(uproject_data.get("EngineAssociation", "")),
                                   unrealeditorcmdpath)

def validate_engine_version(gui, engine_association: str, unrealeditorcmdpath) -> bool:
    """Compares the .uproject EngineAssociation (e.g. "5.9") with Engine/Build/Build.version
    of the engine that UnrealEditor-Cmd belongs to. Source builds (GUID association) are skipped."""

    if not re.fullmatch(r"\d+\.\d+", engine_association):
        add_log(gui, f"EngineAssociation '{engine_association}' is not a version number "
                     "(source build?) - engine version check skipped.")
        return True

    # UnrealEditor-Cmd.exe lives in <Engine>/Binaries/Win64/
    engine_dir = os.path.abspath(os.path.join(os.path.dirname(unrealeditorcmdpath), "..", ".."))
    build_version_path = os.path.join(engine_dir, "Build", "Build.version")

    try:
        with open(build_version_path, "r", encoding="utf-8") as file:
            build_version = json.load(file)
        editor_version = f'{build_version["MajorVersion"]}.{build_version["MinorVersion"]}'
    except (OSError, ValueError, KeyError) as error:
        add_log(gui, f"Cannot determine the engine version of UnrealEditor-Cmd "
                     f"({build_version_path}): {error}")
        return False

    if editor_version != engine_association:
        add_log(gui, f"Engine version mismatch: the project uses Unreal Engine "
                     f"{engine_association}, but UnrealEditor-Cmd belongs to {editor_version} "
                     f"({unrealeditorcmdpath}). Fix the UnrealEditor-Cmd path.")
        return False

    add_log(gui, f"Engine version OK: {editor_version}")
    return True

def is_unreal_line_relevant(line: str) -> bool:
    """Keeps this tool's own log lines and Python errors from the Unreal Editor output."""

    return (UNREAL_LOG_TAG in line
            or "LogPython: Error" in line
            or "Traceback" in line)

def run_unreal_scripts(gui, unrealeditorcmdpath, project, prefix, bp_classes) -> bool:
    """Runs unreal_python_scripts.py inside UnrealEditor-Cmd. Returns True on success.
    project: (project_root, project_name)"""

    with tempfile.NamedTemporaryFile(
        mode="w",
        suffix=".json",
        delete=False,
        encoding="utf-8"
    ) as bp_json:
        json.dump(bp_classes, bp_json)
        bp_json_path = bp_json.name

    command = build_unreal_command(gui, unrealeditorcmdpath, project, prefix, bp_json_path)

    add_log(gui, "Running Unreal Editor to create Blueprints and set project defaults...")

    output = UnrealOutput()

    try:
        return_code = run_and_stream(gui, command, output.collect)
    except OSError as error:
        add_log(gui, f"Failed to run UnrealEditor-Cmd: {error}")
        return False
    finally:
        try:
            os.remove(bp_json_path)
        except OSError:
            pass

    return output.report(gui, return_code)

class UnrealOutput:
    """Collects the result of the Unreal-side scripts from the editor output."""

    def __init__(self):
        self.errors = 0
        self.warnings = 0
        self.markers_seen = set()

    def collect(self, line: str) -> bool:
        """Line filter for run_and_stream: counts errors/warnings/markers,
        returns True for lines that should be shown in the GUI log."""

        if "LogPython: Error" in line or "Traceback" in line:
            self.errors += 1
        elif "LogPython: Warning" in line and UNREAL_LOG_TAG in line:
            self.warnings += 1

        for marker in UNREAL_COMPLETION_MARKERS:
            if UNREAL_LOG_TAG in line and marker in line:
                self.markers_seen.add(marker)

        return is_unreal_line_relevant(line)

    def report(self, gui, return_code: int) -> bool:
        """Logs a summary and returns True only if the scripts fully succeeded."""

        missing = [marker for marker in UNREAL_COMPLETION_MARKERS
                   if marker not in self.markers_seen]

        if self.warnings:
            add_log(gui, f"Unreal Python scripts reported {self.warnings} warning(s) "
                         "- see the log above.")

        if return_code != 0:
            add_log(gui, f"UnrealEditor-Cmd exited with code {return_code}.")
            return False

        if self.errors:
            add_log(gui, f"Unreal Python scripts reported {self.errors} error line(s).")
            return False

        if missing:
            add_log(gui, "Unreal Python scripts did not finish (missing: "
                         + "; ".join(missing) + "). Check that PythonScriptPlugin is enabled.")
            return False

        return True

def build_unreal_command(gui, unrealeditorcmdpath, project, prefix, bp_json_path) -> str:
    """Builds the UnrealEditor-Cmd command line running unreal_python_scripts.py.

    Built as a single string (not a list) because Unreal parses -Key="value" itself;
    subprocess.list2cmdline would escape the inner quotes and break paths with spaces.
    Windows paths cannot contain '"', so wrapping them in quotes is safe."""

    project_root, project_name = project
    uproject_file = os.path.join(project_root, project_name + ".uproject")

    is_default_pawn_class_a_character = gui.ui.checkbuttons["character"].get_state()
    is_game_mode_base = gui.ui.checkbuttons["gamemodebase"].get_state()

    script = os.path.join(get_initialize_project_framework_path(),
                        "unreal_python_scripts.py")

    return " ".join([
        f'"{unrealeditorcmdpath}"',
        f'"{uproject_file}"',
        f'-ExecutePythonScript="{script}"',
        f'-ProjectRoot="{project_root}"',
        f'-BpJsonPath="{bp_json_path}"',
        f'-ProjectName="{project_name}"',
        f'-Prefix="{prefix}"',
        f'-IsDefaultPawnClassACharacter="{is_default_pawn_class_a_character}"',
        f'-IsGameModeBase="{is_game_mode_base}"',
        "-unattended",
        "-NoAssetEditor",
        "-RenderOffscreen",
        "-stdout",
        "-FullStdOutLogOutput",
    ])

def get_core_path(gui):
    """Returns the path to the Core directory in Source/ProjectName/"""

    core_path = {}
    project_root = get_project_root()
    project_name = gui.ui.entries["projectname"].get().strip()

    if gui.ui.checkbuttons["publicprivate"].get_state() == 1:
        core_path["Public"] = os.path.join(project_root, "Source", project_name, "Public", "Core")
        core_path["Private"] = os.path.join(project_root, "Source", project_name, "Private", "Core")
    else:
        core_path["Default"] = os.path.join(project_root, "Source", project_name, "Core")

    return core_path

def create_core_dir(gui):
    """Creates Core directory in Source/ProjectName/"""

    core_path = get_core_path(gui)

    if gui.ui.checkbuttons["publicprivate"].get_state() == 1:
        if os.path.exists(core_path["Public"]):
            add_log(gui, "Directory Public/Core exists")
        else:
            add_log(gui, "Directory Public/Core does not exist - it will be created")
            os.makedirs(core_path["Public"])
        if os.path.exists(core_path["Private"]):
            add_log(gui, "Directory Private/Core exists")
        else:
            add_log(gui, "Directory Private/Core does not exist - it will be created")
            os.makedirs(core_path["Private"])
    else:
        if os.path.exists(core_path["Default"]):
            add_log(gui, "Directory Core exists")
        else:
            add_log(gui, "Directory Core does not exist - it will be created")
            os.makedirs(core_path["Default"])

def get_class_path(gui, class_name):
    """Returns the path to the class directory in Core directory"""

    if class_name in ('GameInstance', 'CheatManager'):
        return get_core_path(gui)["Default"] + '\\'

    return get_core_path(gui)["Default"] + '\\' + class_name + 's\\'

def get_public_class_path(gui, class_name):
    """Returns the path to the class directory in Public/Core directory"""

    if class_name in ('GameInstance', 'CheatManager'):
        return get_core_path(gui)["Public"] + '\\'

    return get_core_path(gui)["Public"] + '\\' + class_name + 's\\'

def get_private_class_path(gui, class_name):
    """Returns the path to the class directory in Private/Core directory"""

    if class_name in ('GameInstance', 'CheatManager'):
        return get_core_path(gui)["Private"] + '\\'

    return get_core_path(gui)["Private"] + '\\' + class_name + 's\\'

def create_class_dir(gui, class_name):
    """Creates a directory for the specified class in the Core directory.
    Logs only directories that are created - the Core directories themselves
    (used by GameInstance and CheatManager) are already reported by create_core_dir."""

    if gui.ui.checkbuttons["publicprivate"].get_state() == 1:
        paths = [get_public_class_path(gui, class_name),
                 get_private_class_path(gui, class_name)]
    else:
        paths = [get_class_path(gui, class_name)]

    for path in paths:
        if not os.path.exists(path):
            add_log(gui, "Directory created: " + path)
            os.mkdir(path)

def create_u_header_file(gui, class_name):
    """Creates a header file for a class that inherits from UObject"""

    if gui.ui.checkbuttons["publicprivate"].get_state() == 1:
        path = get_public_class_path(gui, class_name)
    else:
        path = get_class_path(gui, class_name)

    prefix = gui.ui.entries["prefix"].get().strip()

    project_name = gui.ui.entries["projectname"].get().strip()

    file_name = prefix + class_name + '.h'

    if class_name == 'GameInstance':
        dir_name = 'Engine'
    else:
        dir_name = 'GameFramework'

    file_content = f'''#pragma once

#include "CoreMinimal.h"
#include "{dir_name}/{class_name}.h"
#include "{prefix}{class_name}.generated.h"

UCLASS()
class {project_name.upper()}_API U{prefix}{class_name} : public U{class_name}
{{
    GENERATED_BODY()

}};
'''

    write_new_file(gui, os.path.join(path, file_name), file_content, "Header")

def create_u_cpp_file(gui, class_name):
    """Creates a cpp file for a class that inherits from UObject"""

    if gui.ui.checkbuttons["publicprivate"].get_state() == 1:
        path = get_private_class_path(gui, class_name)
    else:
        path = get_class_path(gui, class_name)

    prefix = gui.ui.entries["prefix"].get().strip()

    file_name = prefix + class_name + '.cpp'

    class_name_dir = class_name + 's'
    if class_name in ('GameInstance', 'CheatManager'):
        class_name_dir = ""

    file_content = f'''#include "Core/{class_name_dir}/{prefix}{class_name}.h"

'''

    write_new_file(gui, os.path.join(path, file_name), file_content, "CPP")

def create_a_header_file(gui, class_name):
    """Creates a header file for a class that inherits from AActor"""

    if gui.ui.checkbuttons["publicprivate"].get_state() == 1:
        path = get_public_class_path(gui, class_name)
    else:
        path = get_class_path(gui, class_name)

    project_name = gui.ui.entries["projectname"].get().strip()

    prefix = gui.ui.entries["prefix"].get().strip()

    file_name = prefix + class_name + '.h'

    parent_class = class_name
    parent_class_include = f'#include "GameFramework/{class_name}.h"'
    if class_name == "ReplaySpectatorPlayerController":
        parent_class_include = '#include "GameFramework/PlayerController.h"'
        parent_class = "PlayerController"
    elif class_name == "ServerStatReplicator":
        parent_class_include = '#include "Engine/ServerStatReplicator.h"'

    file_content = f'''#pragma once

#include "CoreMinimal.h"
{parent_class_include}
#include "{prefix}{class_name}.generated.h"

UCLASS()
class {project_name.upper()}_API A{prefix}{class_name} : public A{parent_class}
{{
    GENERATED_BODY()

}};
'''

    write_new_file(gui, os.path.join(path, file_name), file_content, "Header")

def create_a_cpp_file(gui, class_name):
    """Creates a cpp file for a class that inherits from AActor"""

    if gui.ui.checkbuttons["publicprivate"].get_state() == 1:
        path = get_private_class_path(gui, class_name)
    else:
        path = get_class_path(gui, class_name)

    prefix = gui.ui.entries["prefix"].get().strip()

    file_name = prefix + class_name + '.cpp'

    file_content = f'''#include "Core/{class_name}s/{prefix}{class_name}.h"

'''

    write_new_file(gui, os.path.join(path, file_name), file_content, "CPP")

def write_new_file(gui, file_path, file_content, kind):
    """Writes file_content to file_path only if the file does not exist yet.
    Existing class files are never overwritten, so user code is not lost on re-run."""

    if os.path.exists(file_path):
        add_log(gui, f"{kind} file already exists - skipped (not overwritten): {file_path}")
        return

    with open(file_path, 'x', encoding="utf-8") as file:
        file.write(file_content)

    add_log(gui, f"{kind} file created: {file_path}")

def create_classes(gui):
    """Creates class directories and files for specified UObject and AActor classes"""

    u_classes = ["GameInstance", "CheatManager"]
    for class_name in u_classes:
        create_class_dir(gui, class_name)
        create_u_header_file(gui, class_name)
        create_u_cpp_file(gui, class_name)

    a_classes = ["PlayerController", "PlayerState", "HUD"]

    if gui.ui.checkbuttons["character"].get_state() == 1:
        a_classes.append("Character")
    else:
        a_classes.append("Pawn")

    if gui.ui.checkbuttons["spectatorclasses"].get_state() == 1:
        a_classes.append("SpectatorPawn")
        a_classes.append("ReplaySpectatorPlayerController")

    if gui.ui.checkbuttons["gamemodebase"].get_state() == 1:
        a_classes.append("GameModeBase")
        a_classes.append("GameStateBase")
    else:
        a_classes.append("GameMode")
        a_classes.append("GameState")

    for class_name in a_classes:
        create_class_dir(gui, class_name)
        create_a_header_file(gui, class_name)
        create_a_cpp_file(gui, class_name)

    return u_classes,a_classes

def apply_build_cs_include_fix(gui):
    """Applies legacy public include path settings to a module Build.cs"""

    add_log(gui, "Build.cs update started.")

    try:
        update_build_cs(gui)
    except (IOError, OSError, ValueError) as error:
        add_log(gui, f"Error: {error}")
        add_log(gui, "WARNING: Build.cs was NOT modified. Includes like "
                     "\"Core/<Class>s/<File>.h\" may fail to compile - add the Core include "
                     "path to Build.cs manually.")
    else:
        add_log(gui, "Build.cs update completed.")


def update_build_cs(gui):
    """Updates <ProjectName>.Build.cs with legacy include path settings"""

    project_name = gui.ui.entries["projectname"].get().strip()
    project_root = get_project_root()
    build_cs_path = os.path.join(project_root, "Source", project_name, f"{project_name}.Build.cs")

    if not os.path.exists(build_cs_path):
        raise FileNotFoundError(f"{project_name}.Build.cs not found at {build_cs_path}")

    with open(build_cs_path, "r", encoding="utf-8") as file:
        lines = file.readlines()

    insert_block = [
        "\n",
        "\t\tbLegacyPublicIncludePaths = true;\n",
        "\t\tPublicIncludePaths.AddRange(new string[]\n",
        "\t\t{\n",
        '\t\t\tSystem.IO.Path.Combine(ModuleDirectory, "Core")\n',
        "\t\t});\n"
    ]

    if any("bLegacyPublicIncludePaths" in line for line in lines):
        add_log(gui, "Build.cs already contains legacy include path settings.")
        return

    updated_lines = []
    inserted = False

    i = 0
    while i < len(lines):
        line = lines[i]
        updated_lines.append(line)

        if (not inserted) and ("PrivateDependencyModuleNames.AddRange" in line):
            if ("});" in line) or (");" in line):
                updated_lines.extend(insert_block)
                inserted = True
                i += 1
                continue

            j = i + 1
            while j < len(lines):
                updated_lines.append(lines[j])
                if ("});" in lines[j]) or (");" in lines[j]):
                    updated_lines.extend(insert_block)
                    inserted = True
                    j += 1
                    break
                j += 1

            i = j
            continue

        i += 1

    if not inserted:
        raise ValueError("Failed to locate PrivateDependencyModuleNames.AddRange block in Build.cs")

    backup_path = backup_file(project_root, build_cs_path)
    add_log(gui, f"Backup of Build.cs created: {backup_path}")

    with open(build_cs_path, "w", encoding="utf-8") as file:
        file.writelines(updated_lines)

    add_log(gui, f"Updated {project_name}.Build.cs successfully!")
