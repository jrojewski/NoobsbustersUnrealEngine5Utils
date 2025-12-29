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

### 🔌 Configure Essential Plugins
Prepare a production-ready Unreal Engine environment with minimal effort.

- One-click configuration of essential Unreal Engine plugins
- Prevents common setup and compatibility issues
- Ensures consistency across different machines and team members
- Speeds up onboarding for new developers

### 📦 Optimize Build Size
Keep projects efficient and responsive as they grow.

- Removes unnecessary and generated files safely
- Helps improve build times and iteration speed
- Maintains a clean and manageable project footprint
- Particularly useful for C++ heavy Unreal Engine projects

### 🎯 Generate Target File
Automate the creation of Unreal Engine target configuration files.

- Generates `.Target.cs` files with correct defaults and naming
- Reduces manual boilerplate and configuration errors
- Supports professional C++ build workflows
- Suitable for custom editor and game targets

### 🧹 Clean Project Files
Safely reset project state without impacting source code or configuration.

- Removes `Intermediate`, `Saved`, and other generated directories
- Helps resolve common Unreal Engine build and editor issues
- Keeps repositories clean and professional
- Ideal before commits, builds, or release preparation

## 🎮 Supported Engine Version

- **Unreal Engine:** `5.7`
- **Platform:** `Windows`
- **Project Type:** `C++`

## 📦 Requirements

- Windows 10 / 11
- Python 3.11+
- Unreal Engine 5.7 installed
- Visual Studio 2022 with:
  - C++ workload
  - Game Development with C++
- Epic Games Launcher

## ⚙️ Configuration Fields Explained

| Field | Description |
|-----|-------------|
| Project Name | Name of the Unreal project |
| UnrealEditor-Cmd Path | Path to `UnrealEditor-Cmd.exe` |
| UnrealVersionSelector Path | Path to `Unreal Version Selector` |
| VSWhere Path | Path to `vswhere.exe` used to locate Visual Studio installations |
| Prefix | Class naming prefix

## 🧭 Typical Workflow

1. Download repo to Scripts/NbstdUE5Utils dir in your project directory
2. Launch **Noobsbusters UE5 Utils** - main.py
3. Enter or verify Unreal & Visual Studio paths
4. Configure project preferences
5. Use functionalities of your choice
6. Open the project and start developing 🚀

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
