# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['src\\main.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('assets\\logo.png', 'assets'),
        ('assets\\logo.ico', 'assets'),

        ('src\\buttons\\configure_essential_plugins\\plugins.json',
         'src\\buttons\\configure_essential_plugins'),

        ('src\\buttons\\optimize_build_size\\DefaultPakFileRules.ini',
         'src\\buttons\\optimize_build_size'),

        # Unreal Python scripts — must exist as real .py files on disk
        # because Unreal Editor executes them via -ExecutePythonScript
        ('src\\buttons\\initialize_project_framework\\unreal_python_scripts.py',
         'src\\buttons\\initialize_project_framework'),
        ('src\\buttons\\initialize_project_framework\\unreal_utils.py',
         'src\\buttons\\initialize_project_framework'),
        ('src\\buttons\\initialize_project_framework\\create_blueprint_classes.py',
         'src\\buttons\\initialize_project_framework'),
        ('src\\buttons\\initialize_project_framework\\set_project_defaults.py',
         'src\\buttons\\initialize_project_framework'),

        # Supporting files needed by the Unreal Python scripts for imports
        ('src\\__init__.py', 'src'),
        ('src\\buttons\\__init__.py', 'src\\buttons'),
        ('src\\buttons\\initialize_project_framework\\__init__.py',
         'src\\buttons\\initialize_project_framework'),
        ('src\\utils\\__init__.py', 'src\\utils'),
        ('src\\utils\\path_utils.py', 'src\\utils'),
        ('src\\utils\\resource_utils.py', 'src\\utils'),
    ],
    hiddenimports=[
        'ttkbootstrap',
        'ttkbootstrap.style',
        'ttkbootstrap.themes',
        'ttkbootstrap.themes.standard',
        'ttkbootstrap.themes.user',
        'ttkbootstrap.constants',
        'ttkbootstrap.publisher',
        'ttkbootstrap.colorutils',
        'ttkbootstrap.icons',
        'ttkbootstrap.utility',
        'PIL._tkinter_finder',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='NoobsbustersUE5Utils',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='assets\\logo.ico',
    contents_directory='.',
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='NoobsbustersUE5Utils',
)
