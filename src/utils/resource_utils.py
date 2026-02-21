"""Utility for resolving resource file paths in both dev and frozen (PyInstaller) contexts."""

import os
import sys


def is_frozen() -> bool:
    """Return True if running inside a PyInstaller bundle."""
    return getattr(sys, 'frozen', False)


def get_base_path() -> str:
    """
    Return the base path for bundled read-only resources.

    Frozen (onedir with contents_directory='.'): directory containing the .exe
    Development: the repository root (parent of 'src/')
    """
    if is_frozen():
        return os.path.dirname(sys.executable)
    return os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))


def resource_path(*path_parts: str) -> str:
    """
    Resolve a path to a bundled read-only resource file.

    Usage:
        resource_path("assets", "logo.png")
        resource_path("src", "buttons", "configure_essential_plugins", "plugins.json")
    """
    return os.path.join(get_base_path(), *path_parts)
