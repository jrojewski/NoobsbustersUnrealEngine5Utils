"""Module for functions related to building Unreal Engine solutions."""

import os
import subprocess

from src.utils.log_utils import add_log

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
    out = subprocess.check_output(cmd, text=True).strip().splitlines()
    if not out:
        raise FileNotFoundError("MSBuild.exe not found via vswhere.")

    add_log(gui, "Found MSBuild at: " + out[0])

    return out[0]

def rebuild_solution(gui, sln_path, configuration="Development Editor", platform="Win64"):
    """Rebuilds the given Unreal Engine solution using MSBuild."""

    msbuild = find_msbuild(gui)

    cmd = [
        msbuild,
        sln_path,
        "/t:Rebuild",
        f"/p:Configuration={configuration}",
        f"/p:Platform={platform}",
        "/m",  # parallel build
    ]

    add_log(gui, f"Running: {' '.join(cmd)}")
    add_log(gui, "Rebuilding solution... This may take some time.")

    subprocess.run(cmd, check=False)
