"""Module for generating Visual Studio project files."""

import os
import subprocess

# Path to your Unreal Engine installation
UE5_PATH = "G:\\UnrealEngineSourceCode\\5-5-1"  # Change this to your installation path

# Path to your .uproject file
UPROJECT_FILE = "D:\\TestUE5\\Boink\\Boink.uproject"  # Change this to your project path

# Command to generate Visual Studio project files
command = [
    os.path.join(UE5_PATH, "Engine/Binaries/Win64/UnrealVersionSelector-Win64-Shipping.exe"),
    "/projectfiles",
    UPROJECT_FILE
]

# Execute the command
try:
    subprocess.run(command, check=True)
    print("Visual Studio project files generated successfully.")
except subprocess.CalledProcessError as e:
    print(f"An error occurred: {e}")
