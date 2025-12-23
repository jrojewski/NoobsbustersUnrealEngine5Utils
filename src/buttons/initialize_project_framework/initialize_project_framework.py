"""Module for initializing the Unreal Engine project framework."""

import os
import json
import subprocess
import tempfile
from src.buttons.clean_project_files import clean_project_files
from src.utils.build_utils import rebuild_solution
from src.utils.log_utils import add_log
from src.utils.path_utils import get_project_root_cwd

def initialize(gui):
    """Initializes the project framework by creating Core directories and class files."""

    add_log(gui, "Operation - Initialize Project Framework - started.")

    create_core_dir(gui)

    u_classes, a_classes = create_classes(gui)

    if gui.ui.checkbuttons["publicprivate"].get_state() == 0:
        apply_build_cs_include_fix(gui)

    clean_project_files(gui)

    project_name = gui.ui.entries["projectname"].get()
    project_root = get_project_root_cwd()
    sln_path = project_root + f"{project_name}.sln"
    rebuild_solution(gui, sln_path)

    unrealeditorcmdpath = gui.ui.entries["unrealeditorcmdpath"].get()

    uproject_file = os.path.join(project_root, project_name + ".uproject")

    bp_classes = u_classes + a_classes
    with tempfile.NamedTemporaryFile(
        mode="w",
        suffix=".json",
        delete=False,
        encoding="utf-8"
    ) as bp_json:
        json.dump(bp_classes, bp_json)
        bp_json_path = bp_json.name

    prefix = gui.ui.entries["prefix"].get()

    is_default_pawn_class_a_character = gui.ui.checkbuttons["character"].get_state()

    script = os.path.join(get_project_root_cwd(),
                        "Scripts",
                        "NoobsbustersUnrealEngine5Utils",
                        "src",
                        "buttons",
                        "initialize_project_framework",
                        "unreal_python_scripts.py")

    command = [
        unrealeditorcmdpath,
        uproject_file,
        f"-ExecutePythonScript={script}",
        f'-ProjectRoot="{project_root}"',
        f'-BpJsonPath="{bp_json_path}"',
        f'-ProjectName="{project_name}"',
        f'-Prefix="{prefix}"',
        f'-IsDefaultPawnClassACharacter="{is_default_pawn_class_a_character}"',
        "-unattended",
        "-NoAssetEditor",
        "-RenderOffscreen",
        "-stdout",
        "-FullStdOutLogOutput",
    ]

    subprocess.run(command, check=False)

    add_log(gui, "Operation - Initialize Project Framework - completed.")

def get_core_path(gui):
    """Returns the path to the Core directory in Source/ProjectName/"""

    core_path = {}
    project_root = get_project_root_cwd()
    project_name = gui.ui.entries["projectname"].get()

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
            add_log(gui, "Directory Core does not exist - Public/Core dir wil be created")
            os.makedirs(core_path["Public"])
        if os.path.exists(core_path["Private"]):
            add_log(gui, "Directory Private/Core exists")
        else:
            add_log(gui, "Directory Core does not exist - Private/Core dir wil be created")
            os.makedirs(core_path["Private"])
    else:
        if os.path.exists(core_path["Default"]):
            add_log(gui, "Directory Core exists")
        else:
            add_log(gui, "Directory Core does not exist - Core dir wil be created")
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
    """Creates a directory for the specified class in the Core directory"""

    if gui.ui.checkbuttons["publicprivate"].get_state() == 1:
        path = get_public_class_path(gui, class_name)

        if os.path.exists(path):
            add_log(gui, "Directory " + path + " exist")
        else:
            add_log(gui, "Directory does not exist - " + path + " dir wil be created")
            os.mkdir(path)

        path = get_private_class_path(gui, class_name)

        if os.path.exists(path):
            add_log(gui, "Directory " + path + " exist")
        else:
            add_log(gui, "Directory does not exist - " + path + " dir wil be created")
            os.mkdir(path)
    else:
        path = get_class_path(gui, class_name)

        if os.path.exists(path):
            add_log(gui, "Directory " + path + " exist")
        else:
            add_log(gui, "Directory does not exist - " + path + " dir wil be created")
            os.mkdir(path)

def create_u_header_file(gui, class_name):
    """Creates a header file for a class that inherits from UObject"""

    if gui.ui.checkbuttons["publicprivate"].get_state() == 1:
        path = get_public_class_path(gui, class_name)
    else:
        path = get_class_path(gui, class_name)

    prefix = gui.ui.entries["prefix"].get()

    project_name = gui.ui.entries["projectname"].get()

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

    with open(os.path.join(path + file_name), 'w', encoding="utf-8") as file:
        file.write(file_content)

    add_log(gui, "Header file created: " + os.path.join(path + file_name))

def create_u_cpp_file(gui, class_name):
    """Creates a cpp file for a class that inherits from UObject"""

    if gui.ui.checkbuttons["publicprivate"].get_state() == 1:
        path = get_private_class_path(gui, class_name)
    else:
        path = get_class_path(gui, class_name)

    prefix = gui.ui.entries["prefix"].get()

    file_name = prefix + class_name + '.cpp'

    class_name_dir = class_name + 's'
    if class_name in ('GameInstance', 'CheatManager'):
        class_name_dir = ""

    file_content = f'''#include "Core/{class_name_dir}/{prefix}{class_name}.h"

'''

    with open(os.path.join(path, file_name), 'w', encoding="utf-8") as file:
        file.write(file_content)

    add_log(gui, "CPP file created: " + os.path.join(path, file_name))

def create_a_header_file(gui, class_name):
    """Creates a header file for a class that inherits from AActor"""

    if gui.ui.checkbuttons["publicprivate"].get_state() == 1:
        path = get_public_class_path(gui, class_name)
    else:
        path = get_class_path(gui, class_name)

    project_name = gui.ui.entries["projectname"].get()

    prefix = gui.ui.entries["prefix"].get()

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

    with open(os.path.join(path, file_name), 'w', encoding="utf-8") as file:
        file.write(file_content)

    add_log(gui, "Header file created: " + os.path.join(path, file_name))

def create_a_cpp_file(gui, class_name):
    """Creates a cpp file for a class that inherits from AActor"""

    if gui.ui.checkbuttons["publicprivate"].get_state() == 1:
        path = get_private_class_path(gui, class_name)
    else:
        path = get_class_path(gui, class_name)

    prefix = gui.ui.entries["prefix"].get()

    file_name = prefix + class_name + '.cpp'

    file_content = f'''#include "Core/{class_name}s/{prefix}{class_name}.h"

'''

    with open(os.path.join(path, file_name), 'w', encoding="utf-8") as file:
        file.write(file_content)

    add_log(gui, "CPP file created: " + os.path.join(path, file_name))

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
    else:
        add_log(gui, "Build.cs update completed.")


def update_build_cs(gui):
    """Updates <ProjectName>.Build.cs with legacy include path settings"""

    project_name = gui.ui.entries["projectname"].get()
    project_root = get_project_root_cwd()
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
        '\t\t\tPath.Combine(ModuleDirectory, "Core")\n',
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

    with open(build_cs_path, "w", encoding="utf-8") as file:
        file.writelines(updated_lines)

    add_log(gui, f"Updated {project_name}.Build.cs successfully!")
