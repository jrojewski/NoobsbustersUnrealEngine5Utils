"""Create Blueprint Classes from C++ classes defined in a JSON file."""

import json
# This script must be run inside Unreal Editor
# pylint: disable=import-error
import unreal
from src.buttons.initialize_project_framework.unreal_utils import (
    get_cmd_arg,
    log,
    log_warn,
    log_err,
    load_required_modules)

def create_blueprint(
    class_to_create: str,
    project_name: str,
    prefix: str,
):
    """Create a Blueprint class from the given C++ class."""

    bp_class_dir = f"{class_to_create}s"
    if class_to_create in ("GameInstance", "CheatManager"):
        bp_class_dir = ""

    cpp_class_path = f"/Script/{project_name}.{prefix}{class_to_create}"
    package_path = f"/Game/{project_name}/00_Core/{bp_class_dir}"
    blueprint_name = f"BP_{prefix}{class_to_create}"

    log(f"Loading C++ class: {cpp_class_path}")
    cpp_class = unreal.load_object(None, cpp_class_path)
    if not cpp_class:
        log_err(f"FAILED: Cannot load C++ class at path: {cpp_class_path}")
        return

    existing_path = f"{package_path}/{blueprint_name}"
    if unreal.EditorAssetLibrary.does_asset_exist(existing_path):
        log_warn(f"Blueprint already exists: {existing_path}")
        return

    factory = unreal.BlueprintFactory()
    factory.set_editor_property("ParentClass", cpp_class)

    asset_tools = unreal.AssetToolsHelpers.get_asset_tools()

    bp = asset_tools.create_asset(
        asset_name=blueprint_name,
        package_path=package_path,
        asset_class=unreal.Blueprint,
        factory=factory,
    )

    if not bp:
        log_err(
            "FAILED: BlueprintFactory returned None."
            "This usually means missing modules or running in invalid mode."
        )
        return

    unreal.BlueprintEditorLibrary.compile_blueprint(bp)
    unreal.EditorAssetLibrary.save_loaded_asset(bp)
    log(f"SUCCESS: Blueprint created - {bp.get_path_name()}")

def main():
    """Main point of the script to create a Blueprints from a C++ classess."""

    log("Operation - Create Blueprint Classes - started.")

    required_modules = [
        "Kismet",
        "BlueprintGraph",
        "KismetCompiler",
        "UnrealEd",
        "EditorScriptingUtilities",
    ]
    load_required_modules(required_modules)

    bp_json_path = get_cmd_arg("BpJsonPath")
    project_name = get_cmd_arg("ProjectName")
    prefix = get_cmd_arg("Prefix")
    log(f"BpJsonPath={bp_json_path} ProjectName={project_name} Prefix={prefix}")
    if not bp_json_path or not project_name or not prefix:
        raise RuntimeError("Missing -BpJsonPath=, -ProjectName=, or -Prefix= on command line")

    with open(bp_json_path, "r", encoding="utf-8") as file:
        bp_classes = json.load(file)

    for class_to_create in bp_classes:
        create_blueprint(class_to_create, project_name, prefix)

    log("Operation - Create Blueprint Classes - completed.")

main()
