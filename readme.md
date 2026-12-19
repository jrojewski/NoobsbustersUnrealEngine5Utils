# 🛠️ Noobsbusters Unreal Engine 5 Utils 

**Noobsbusters Unreal Engine 5 Utils** is a professional-grade desktop utility designed to **accelerate Unreal Engine 5 C++ project setup, maintenance, and optimization**.

Built with real-world production workflows in mind, this tool automates repetitive, error-prone tasks that Unreal developers face daily—allowing teams to focus on **gameplay, systems, and performance**, not boilerplate.

> ⭐ If this tool saves you time, consider starring the repository.

## 📸 Preview

<img width="972" height="860" alt="image" src="https://github.com/user-attachments/assets/87683c5a-35f0-44ad-8ed6-8ccab2a1be7d" />

## 🚀 Key Features

### 🧱 Initialize Project Framework
Quickly bootstrap a clean, scalable Unreal Engine 5 C++ project using proven industry practices.

- Automatically generates a well-organized project structure
- Optional `Public` / `Private` source directory layout
- Enforces consistent class naming via configurable prefixes
- Suitable for brand-new projects as well as professional team workflows
- Reduces setup time and improves long-term maintainability
- Safe to re-run: existing class files are never overwritten (they are skipped and logged)
- Stops at the first failing step (clean, project files, rebuild, Unreal scripts) and reports which one failed
- Before changing anything, checks that `PythonScriptPlugin` and `EditorScriptingUtilities` are enabled in the `.uproject` and that the `UnrealEditor-Cmd` path belongs to the engine version the project uses (`EngineAssociation`, e.g. `5.9`) — on a mismatch it aborts
- ⚠️ Internally runs **Clean Project Files** without asking (deletes `.vs`, `Binaries`, `DerivedDataCache`, `Intermediate`, `Saved` and the `.sln`) followed by a full **Rebuild** — close Unreal Editor and Visual Studio first
- Runs Unreal Editor headless to create Blueprints and set project defaults; the editor closes itself when the scripts finish

### 🔌 Configure Essential Plugins
Prepare a production-ready Unreal Engine environment with minimal effort.

- One-click configuration of essential Unreal Engine plugins
- ⚠️ Intended for a **fresh project right after creation** — a confirmation dialog explains this and lists plugins currently enabled in your `.uproject` that would be disabled
- Merges with the existing plugin list — plugins not on the list are kept
- `PythonScriptPlugin` and `EditorScriptingUtilities` are always kept enabled (required by Initialize Project Framework)
- Note: `RiderSourceCodeAccess` (and other IDE integrations) are disabled by the list — re-enable it if you use JetBrains Rider
- Prevents common setup and compatibility issues
- Ensures consistency across different machines and team members
- Speeds up onboarding for new developers

### 📦 Optimize Build Size
Keep projects efficient and responsive as they grow.

- Sets `bSkipEditorContent` and `bCookMapsOnly` in `DefaultGame.ini` and adds `DefaultPakFileRules.ini` excluding editor-only engine content
- Adds `/Game/<ProjectName>` to `DirectoriesToAlwaysCook`, so dynamically loaded project assets are not dropped by `bCookMapsOnly` — add any other dynamically loaded directories there yourself
- Helps improve build times and iteration speed
- Maintains a clean and manageable project footprint
- Particularly useful for C++ heavy Unreal Engine projects

### 🎯 Generate Target File
Automate the creation of Unreal Engine target configuration files.

- Generates `.Target.cs` files with correct defaults and naming
- Target type selectable: `Game`, `Editor`, `Client`, `Server`
- Uses `BuildSettingsVersion.Latest` / `EngineIncludeOrderVersion.Latest`, so it works with any installed engine version without changes
- Asks before overwriting an existing target file
- Reduces manual boilerplate and configuration errors
- Supports professional C++ build workflows

### 🧹 Clean Project Files
Safely reset project state without impacting source code or configuration.

- Removes `.vs`, `Binaries`, `DerivedDataCache`, `Intermediate`, `Saved` and `<ProjectName>.sln`, then regenerates Visual Studio project files
- Asks for confirmation with the list of paths before deleting anything
- Helps resolve common Unreal Engine build and editor issues
- Keeps repositories clean and professional
- Ideal before commits, builds, or release preparation

## 🎮 Supported Engine Version

- **Unreal Engine:** `5.7` or newer (e.g. `5.9`) — no engine version is hard-coded in the tool
- **Platform:** `Windows`
- **Project Type:** `C++`

## 🛡️ Safety

- Every operation first checks that `<ProjectDir>/<ProjectName>.uproject` exists; otherwise nothing is touched
- Before modifying `.uproject`, `DefaultGame.ini`, `DefaultEngine.ini`, `DefaultPakFileRules.ini`, `<ProjectName>.Build.cs` or an existing `.Target.cs`, a timestamped copy is saved to `<ProjectDir>/.nbstd_backups/` — the 5 newest copies of each file are kept (you may want to add this folder to your project's `.gitignore`)
- Errors from MSBuild and Unreal Editor Python scripts are shown in the log, and an operation is reported as `completed` only when it really succeeded
- Closing the window while an operation is running asks for confirmation (closing may leave files partially written)
- Paths with spaces (project, engine, tool location) are supported

## 📦 Requirements

- Windows 10 / 11
- Unreal Engine 5.7 or newer installed
- Visual Studio version supported by your Unreal Engine version, with:
  - C++ workload
  - Game Development with C++
- Epic Games Launcher
- An existing Unreal Engine **C++** project with generated Visual Studio project files (`<ProjectName>.sln`)
- The following plugins enabled in the project (required by **Initialize Project Framework**, which runs Python scripts inside Unreal Editor via `-ExecutePythonScript`):
  - **Python Editor Script Plugin** (`PythonScriptPlugin`)
  - **Editor Scripting Utilities** (`EditorScriptingUtilities`)
- Python 3.11+ — **only** when running the tool from source. The released `.exe` does not need Python, and the Unreal-side scripts use the Python embedded in Unreal Engine.

## ⚙️ Configuration Fields Explained

| Field | Description |
|-----|-------------|
| Project Name | Name of the Unreal project — must exactly match the `.uproject` file name (without extension), e.g. `MyGame` for `MyGame.uproject` |
| UnrealEditor-Cmd Path | Path to `UnrealEditor-Cmd.exe` |
| UnrealVersionSelector Path | Path to `Unreal Version Selector` |
| VSWhere Path | Path to `vswhere.exe` used to locate Visual Studio installations |
| Prefix | Class naming prefix — required, letters/digits/underscores only, must not start with a digit |

## 🧭 Typical Workflow

1. Create (or open) an Unreal Engine 5.7+ **C++** project and make sure its Visual Studio project files (`<ProjectName>.sln`) are generated
2. Enable the **Python Editor Script Plugin** and **Editor Scripting Utilities** plugins in the project (Edit → Plugins), then restart the editor and close it
3. Download the latest release and extract it into `<ProjectDir>/Scripts/NbstdUE5Utils` — the `.exe` must end up exactly two levels below the project directory:
   ```
   <ProjectDir>/
   ├── <ProjectName>.uproject
   ├── <ProjectName>.sln
   ├── Source/
   └── Scripts/
       └── NbstdUE5Utils/
           └── NoobsbustersUE5Utils.exe
   ```
4. Launch **NoobsbustersUE5Utils.exe** (double-click, shortcut or terminal — all work)
   > ℹ️ The project directory is resolved from the `.exe` location (two levels up), not from the current working directory.
5. Enter or verify Unreal & Visual Studio paths
6. Configure project preferences (Project Name must match the `.uproject` file name)
7. Use functionalities of your choice
8. Open the project and start developing 🚀

## 🐍 Running From Source

1. Clone the repository into `<ProjectDir>/Scripts/<AnyFolderName>` (the repository root must be exactly two levels below the project directory)
2. Create a virtual environment and install dependencies:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```
3. Run the tool from the repository root:
   ```powershell
   .\.venv\Scripts\python.exe -m src.main
   ```

To build the `.exe` yourself (PyInstaller is not listed in `requirements.txt` and must be installed separately):

```powershell
.\.venv\Scripts\python.exe -m pip install pyinstaller
.\.venv\Scripts\python.exe -m PyInstaller main.spec --noconfirm
```

The build is written to `dist/NoobsbustersUE5Utils/`.

## 🧠 Why This Tool Exists

Unreal Engine is powerful but **time is lost repeatedly** on:
- Manual project cleanup
- Boilerplate class creation
- Misconfigured project setups
- Inconsistent folder structures

This tool solves that problem by:
- Codifying best practices
- Reducing human error
- Speeding up onboarding for new team members
- Improving long-term project maintainability

## 🏗️ Architecture Philosophy

- Automation over repetition
- Safe defaults with explicit options
- Production-first mindset
- Designed for **solo devs and professional teams**
- Extensible foundation for future tooling

## 🤝 Contribution

This project is currently maintained as a **personal professional tool**, but constructive feedback, issues, and ideas are welcome.

## 📄 License

MIT License  
Free to use in personal and commercial projects.
