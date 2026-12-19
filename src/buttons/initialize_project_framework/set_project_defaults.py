"""
Set Project Defaults like GameMode, GameInstance, PlayerController (CheatManager), etc.

- Sets Maps & Modes defaults (persisted to DefaultEngine.ini)
- Sets GameMode BP class defaults (Pawn/PC/HUD/States...)
- Sets PlayerController cheat_class

This script must be run inside Unreal Editor.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from typing import Optional

# pylint: disable=import-error
import unreal

from src.buttons.initialize_project_framework.unreal_utils import (
    get_cmd_arg,
    log,
    log_err,
    load_required_modules,
    backup_file,
)

_SECTION = r"/Script/EngineSettings.GameMapsSettings"

@dataclass(frozen=True)
class ProjectArgs:
    """Command-line arguments needed by this operation."""

    project_root: str
    project_name: str
    prefix: str
    is_default_pawn_character: int
    is_game_mode_base: int

    @staticmethod
    def from_cmdline() -> "ProjectArgs":
        """Parse and validate required command line args."""

        project_root = get_cmd_arg("ProjectRoot")
        project_name = get_cmd_arg("ProjectName")
        prefix = get_cmd_arg("Prefix")
        is_default_pawn_class_a_character = get_cmd_arg("IsDefaultPawnClassACharacter")

        if (
            not project_root
            or not project_name
            or not prefix
            or is_default_pawn_class_a_character is None
        ):
            raise RuntimeError(
                "Missing -ProjectRoot=, -ProjectName=, -Prefix=, "
                "or -IsDefaultPawnClassACharacter= on command line"
            )

        try:
            pawn_flag = int(is_default_pawn_class_a_character)
        except (TypeError, ValueError) as error:
            raise RuntimeError(
                "-IsDefaultPawnClassACharacter must be an int (0/1)"
            ) from error

        try:
            game_mode_base_flag = int(get_cmd_arg("IsGameModeBase") or 0)
        except (TypeError, ValueError) as error:
            raise RuntimeError("-IsGameModeBase must be an int (0/1)") from error

        return ProjectArgs(
            project_root=project_root,
            project_name=project_name,
            prefix=prefix,
            is_default_pawn_character=pawn_flag,
            is_game_mode_base=game_mode_base_flag,
        )


@dataclass(frozen=True)
class BlueprintPaths:
    """Blueprint asset paths used by the defaults setup."""

    base: str
    prefix: str
    is_game_mode_base: int = 0

    @property
    def game_mode(self) -> str:
        """GameMode (or GameModeBase) BP asset path (no .BP suffix)."""
        if self.is_game_mode_base == 1:
            return f"{self.base}/GameModeBases/BP_{self.prefix}GameModeBase"
        return f"{self.base}/GameModes/BP_{self.prefix}GameMode"

    @property
    def game_instance(self) -> str:
        """GameInstance BP asset path (no folder)."""
        return f"{self.base}/BP_{self.prefix}GameInstance"

    @property
    def player_controller(self) -> str:
        """PlayerController BP asset path."""
        return f"{self.base}/PlayerControllers/BP_{self.prefix}PlayerController"

    @property
    def cheat_manager(self) -> str:
        """CheatManager BP asset path (no folder)."""
        return f"{self.base}/BP_{self.prefix}CheatManager"

    def default_pawn(self, is_character: int) -> str:
        """Default pawn BP asset path (Character or Pawn)."""
        if is_character == 1:
            return f"{self.base}/Characters/BP_{self.prefix}Character"
        return f"{self.base}/Pawns/BP_{self.prefix}Pawn"

    @property
    def hud(self) -> str:
        """HUD BP asset path."""
        return f"{self.base}/HUDs/BP_{self.prefix}HUD"

    @property
    def game_state(self) -> str:
        """GameState (or GameStateBase) BP asset path."""
        if self.is_game_mode_base == 1:
            return f"{self.base}/GameStateBases/BP_{self.prefix}GameStateBase"
        return f"{self.base}/GameStates/BP_{self.prefix}GameState"

    @property
    def player_state(self) -> str:
        """PlayerState BP asset path."""
        return f"{self.base}/PlayerStates/BP_{self.prefix}PlayerState"

def normalize_object_path(asset_path: str) -> str:
    """
    Convert '/Game/X/BP_Foo' -> '/Game/X/BP_Foo.BP_Foo'
    If already has '.', keep it.
    """
    if "." in asset_path:
        return asset_path
    name = asset_path.split("/")[-1]
    return f"{asset_path}.{name}"


def does_asset_exist(asset_path: str) -> bool:
    """Return True if an asset exists at the given path."""
    return unreal.EditorAssetLibrary.does_asset_exist(asset_path)


def load_bp_asset(asset_path: str) -> Optional[unreal.Blueprint]:
    """Load a Blueprint asset (unreal.Blueprint) from a /Game path."""
    if not does_asset_exist(asset_path):
        log_err(f"BP asset does not exist: {asset_path}")
        return None

    asset = unreal.EditorAssetLibrary.load_asset(asset_path)
    if not asset:
        log_err(f"Failed to load asset: {asset_path}")
        return None

    if not isinstance(asset, unreal.Blueprint):
        log_err(f"Asset is not a Blueprint: {asset_path} (type={type(asset)})")
        return None

    return asset


def load_bp_generated_class(asset_path: str):
    """
    Load the generated class (UClass) of a Blueprint via EditorAssetLibrary.
    This avoids the 'builtin_function_or_method_with_closure' problem.
    """
    obj_path = normalize_object_path(asset_path)
    try:
        return unreal.EditorAssetLibrary.load_blueprint_class(obj_path)
    except RuntimeError as error:
        log_err(f"load_blueprint_class failed for {obj_path}: {error}")
        return None


def get_soft_class_path_from_bp(asset_path: str) -> Optional[unreal.SoftClassPath]:
    """Return a SoftClassPath pointing to the BP generated class."""
    bp_gen_class = load_bp_generated_class(asset_path)
    if not bp_gen_class:
        return None
    try:
        # e.g. /Game/.../BP_X.BP_X_C
        return unreal.SoftClassPath(bp_gen_class.get_path_name())
    except RuntimeError as error:
        log_err(f"SoftClassPath construction failed for {asset_path}: {error}")
        return None


def set_bp_cdo_class_property(
    bp_asset_path: str,
    prop_name: str,
    class_to_assign,
) -> bool:
    """
    Set a class property on a Blueprint's CDO (class defaults).
    Example: GameMode CDO.default_pawn_class = BP_Character_C
    """
    bp = load_bp_asset(bp_asset_path)
    if not bp:
        return False

    bp_gen_class = load_bp_generated_class(bp_asset_path)
    if not bp_gen_class:
        log_err(f"No generated class for: {bp_asset_path}")
        return False

    try:
        cdo = unreal.get_default_object(bp_gen_class)
    except RuntimeError as error:
        log_err(f"get_default_object failed for {bp_asset_path}: {error}")
        return False

    if not cdo:
        log_err(f"No CDO for: {bp_asset_path}")
        return False

    try:
        cdo.set_editor_property(prop_name, class_to_assign)
        unreal.EditorAssetLibrary.save_loaded_asset(bp)
        assigned = (class_to_assign.get_path_name()
                    if hasattr(class_to_assign, "get_path_name") else class_to_assign)
        log(f"Set {bp_asset_path} CDO.{prop_name} = {assigned}")
        return True
    except RuntimeError as error:
        log_err(f"Failed setting {bp_asset_path} CDO.{prop_name}: {error}")
        return False

def write_or_update_ini_key(
    ini_text: str,
    section: str,
    key: str,
    value: str,
) -> str:
    """
    Minimal INI patcher:
    - Ensures [section] exists
    - Sets key=value in that section (replaces if exists, appends otherwise)
    """

    section_header = f"[{section}]"
    if section_header not in ini_text:
        if not ini_text.endswith("\n"):
            ini_text += "\n"
        ini_text += f"\n{section_header}\n{key}={value}\n"
        return ini_text

    pattern = re.compile(r"^\[" + re.escape(section) + r"\]\s*$", re.MULTILINE)
    match = pattern.search(ini_text)
    if not match:
        return ini_text

    start = match.end()
    next_section = re.search(r"^\[.+\]\s*$", ini_text[start:], re.MULTILINE)
    end = start + next_section.start() if next_section else len(ini_text)

    section_body = ini_text[start:end]
    key_pattern = re.compile(r"^" + re.escape(key) + r"\s*=.*$", re.MULTILINE)

    if key_pattern.search(section_body):
        section_body = key_pattern.sub(f"{key}={value}", section_body)
    else:
        if not section_body.endswith("\n"):
            section_body += "\n"
        section_body += f"{key}={value}\n"

    return ini_text[:start] + section_body + ini_text[end:]


def persist_maps_modes_to_defaultengine(
    project_root: str,
    global_default_gamemode: Optional[str],
    game_instance_class: Optional[str],
) -> bool:
    """
    Persist to Config/DefaultEngine.ini so Project Settings actually updates.

    Values must be class paths, e.g.:
      GlobalDefaultGameMode=/Game/.../BP_XGameMode.BP_XGameMode_C
      GameInstanceClass=/Game/.../BP_XGameInstance.BP_XGameInstance_C
    """

    cfg_dir = os.path.join(project_root, "Config")
    os.makedirs(cfg_dir, exist_ok=True)

    ini_path = os.path.join(cfg_dir, "DefaultEngine.ini")
    try:
        if os.path.exists(ini_path):
            with open(ini_path, "r", encoding="utf-8") as file_in:
                ini_text = file_in.read()
        else:
            ini_text = ""
    except OSError as error:
        log_err(f"Failed reading {ini_path}: {error}")
        return False

    changed = False

    if global_default_gamemode:
        ini_text = write_or_update_ini_key(
            ini_text=ini_text,
            section=_SECTION,
            key="GlobalDefaultGameMode",
            value=global_default_gamemode,
        )
        log(f"DefaultEngine.ini: GlobalDefaultGameMode = {global_default_gamemode}")
        changed = True

    if game_instance_class:
        ini_text = write_or_update_ini_key(
            ini_text=ini_text,
            section=_SECTION,
            key="GameInstanceClass",
            value=game_instance_class,
        )
        log(f"DefaultEngine.ini: GameInstanceClass = {game_instance_class}")
        changed = True

    if not changed:
        return True

    try:
        backup_path = backup_file(project_root, ini_path)
        if backup_path:
            log(f"Backup of DefaultEngine.ini created: {backup_path}")
        with open(ini_path, "w", encoding="utf-8") as file_out:
            file_out.write(ini_text)
        return True
    except OSError as error:
        log_err(f"Failed writing {ini_path}: {error}")
        return False

def set_maps_and_modes_in_memory(paths: BlueprintPaths) -> tuple[Optional[str], Optional[str]]:
    """Set Maps & Modes in-memory and return generated class path strings."""

    maps = unreal.GameMapsSettings.get_game_maps_settings()

    gm_soft = get_soft_class_path_from_bp(paths.game_mode)
    gi_soft = get_soft_class_path_from_bp(paths.game_instance)

    if gm_soft:
        # No success log here - the class path is logged when DefaultEngine.ini is written
        maps.set_editor_property("global_default_game_mode", gm_soft)
    else:
        log_err("Could not resolve GameMode SoftClassPath (skipping in-memory set).")

    if gi_soft:
        maps.set_editor_property("game_instance_class", gi_soft)
    else:
        log_err("Could not resolve GameInstance SoftClassPath (skipping in-memory set).")

    gm_class = load_bp_generated_class(paths.game_mode)
    gi_class = load_bp_generated_class(paths.game_instance)

    gm_class_path = gm_class.get_path_name() if gm_class else None
    gi_class_path = gi_class.get_path_name() if gi_class else None

    return gm_class_path, gi_class_path


def set_gamemode_cdo_defaults(paths: BlueprintPaths, is_character: int) -> None:
    """Apply GameMode Blueprint CDO defaults (Pawn/PC/HUD/States...)."""

    pawn_class = load_bp_generated_class(paths.default_pawn(is_character))
    pc_class = load_bp_generated_class(paths.player_controller)
    hud_class = load_bp_generated_class(paths.hud)
    gs_class = load_bp_generated_class(paths.game_state)
    ps_class = load_bp_generated_class(paths.player_state)

    if pawn_class:
        set_bp_cdo_class_property(paths.game_mode, "default_pawn_class", pawn_class)
    if pc_class:
        set_bp_cdo_class_property(paths.game_mode, "player_controller_class", pc_class)
    if hud_class:
        set_bp_cdo_class_property(paths.game_mode, "hud_class", hud_class)
    if gs_class:
        set_bp_cdo_class_property(paths.game_mode, "game_state_class", gs_class)
    if ps_class:
        set_bp_cdo_class_property(paths.game_mode, "player_state_class", ps_class)


def set_playercontroller_cheat_class(paths: BlueprintPaths) -> None:
    """Set PlayerController.cheat_class to the configured CheatManager BP class."""

    cheat_class = load_bp_generated_class(paths.cheat_manager)
    if cheat_class:
        set_bp_cdo_class_property(paths.player_controller, "cheat_class", cheat_class)
    else:
        log_err(
            "CheatManager BP class not found; "
            "skipping PlayerController.cheat_class."
        )


def main() -> None:
    """Entry point: orchestrates the defaults setup."""

    log("Operation - Set Project Defaults - started.")

    required_modules = [
        "EngineSettings",
        "UnrealEd",
        "EditorScriptingUtilities",
        "Kismet",
        "BlueprintGraph",
        "KismetCompiler",
    ]
    load_required_modules(required_modules)

    args = ProjectArgs.from_cmdline()
    base = f"/Game/{args.project_name}/00_Core"
    paths = BlueprintPaths(base=base, prefix=args.prefix,
                           is_game_mode_base=args.is_game_mode_base)

    log(f"is_default_pawn_class_a_character={args.is_default_pawn_character}, "
        f"is_game_mode_base={args.is_game_mode_base}")

    gm_class_path, gi_class_path = set_maps_and_modes_in_memory(paths)

    persist_ok = persist_maps_modes_to_defaultengine(
        project_root=args.project_root,
        global_default_gamemode=gm_class_path,
        game_instance_class=gi_class_path,
    )
    if not persist_ok:
        log_err(
            "Failed to persist Maps & Modes to DefaultEngine.ini "
            "(settings may not stick)."
        )

    set_gamemode_cdo_defaults(paths, args.is_default_pawn_character)
    set_playercontroller_cheat_class(paths)

    log("Operation - Set Project Defaults - completed.")

main()
