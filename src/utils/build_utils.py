"""Module for functions related to building Unreal Engine solutions."""

import os
import re
import subprocess
import sys

from src.utils.log_utils import add_log

# Do not open an empty console window for child processes - their output goes to the GUI log
_CREATION_FLAGS = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0

# MSBuild (a console app) writes redirected output in the OEM code page
# (e.g. cp852 on Polish Windows), not in UTF-8.
_MSBUILD_ENCODING = "oem" if sys.platform == "win32" else "utf-8"

def run_and_stream(gui, cmd, line_filter=None, encoding="utf-8", env=None) -> int:
    """
    Runs cmd, forwards its output lines (optionally filtered) to the GUI log
    and returns the process exit code. Raises OSError if the process cannot start.
    """

    with subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        stdin=subprocess.DEVNULL,
        text=True,
        encoding=encoding,
        errors="replace",
        creationflags=_CREATION_FLAGS,
        env=env,
    ) as process:
        for raw_line in process.stdout:
            line = raw_line.rstrip()
            if line and (line_filter is None or line_filter(line)):
                add_log(gui, line)

        return process.wait()

# UnrealBuildTool progress lines, e.g. "[3/12] Compile [x64] MyActor.cpp"
_UBT_PROGRESS_LINE = re.compile(r"^\s*\[\d+/\d+\]\s")

def is_msbuild_line_relevant(line: str) -> bool:
    """Keeps MSBuild errors, UnrealBuildTool progress and the final build summary."""

    lowered = line.lower()
    return (_UBT_PROGRESS_LINE.match(line) is not None
            or ": error" in lowered
            or "build succeeded" in lowered
            or "build failed" in lowered
            or "error(s)" in lowered
            or "warning(s)" in lowered)

def find_msbuild(gui):
    """Finds the latest MSBuild.exe using vswhere.exe."""

    vswhere = gui.ui.entries["vswherepath"].get()
    if not os.path.exists(vswhere):
        raise FileNotFoundError("vswhere.exe not found. Install Visual Studio or Build Tools.")

    cmd = [
        vswhere,
        "-latest",
        "-products", "*",
        "-requires", "Microsoft.Component.MSBuild",
        "-find", r"MSBuild\**\Bin\MSBuild.exe",
    ]
    out = subprocess.check_output(cmd, text=True,
                                  creationflags=_CREATION_FLAGS).strip().splitlines()
    if not out:
        raise FileNotFoundError("MSBuild.exe not found via vswhere.")

    add_log(gui, "Found MSBuild at: " + out[0])

    return out[0]

def rebuild_solution(gui, sln_path, configuration="Development Editor", platform="Win64") -> bool:
    """Rebuilds the game project of the given Unreal Engine solution using MSBuild.
    Returns True on success.

    Only the game project (solution folder "Games", named like the .sln) is rebuilt -
    the same as "Rebuild" on the project in Visual Studio. Rebuilding the whole solution
    would also rebuild the engine's C# programs (UnrealBuildTool, AutomationTool, ...),
    which fails with NETSDK1004 (no NuGet restore) and is not needed for an installed engine."""

    if not os.path.isfile(sln_path):
        add_log(gui, f"Solution file not found: {sln_path}")
        return False

    try:
        msbuild = find_msbuild(gui)
    except (OSError, subprocess.CalledProcessError) as error:
        add_log(gui, f"Error: {error}")
        return False

    game_project = os.path.splitext(os.path.basename(sln_path))[0]

    cmd = [
        msbuild,
        sln_path,
        f"/t:Games\\{game_project}:Rebuild",
        f"/p:Configuration={configuration}",
        f"/p:Platform={platform}",
        "/m",  # parallel build
        "/nodeReuse:false",  # do not leave idle MSBuild processes behind
        "/nologo",
    ]

    add_log(gui, f"Running: {' '.join(cmd)}")
    add_log(gui, f"Rebuilding {game_project}... This may take some time.")

    # Ask MSBuild for English messages (when the English language pack is available),
    # so the summary lines matched by is_msbuild_line_relevant are not localized.
    env = dict(os.environ, VSLANG="1033")

    try:
        return_code = run_and_stream(gui, cmd, is_msbuild_line_relevant,
                                     encoding=_MSBUILD_ENCODING, env=env)
    except OSError as error:
        add_log(gui, f"Failed to run MSBuild: {error}")
        return False

    if return_code != 0:
        add_log(gui, f"MSBuild failed with exit code {return_code}.")
        return False

    add_log(gui, f"{game_project} rebuilt successfully.")
    return True
