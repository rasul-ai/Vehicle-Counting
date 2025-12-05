# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_submodules, collect_data_files
import os

# Collect hidden imports
hiddenimports = []
hiddenimports += collect_submodules('ultralytics')
hiddenimports += collect_submodules('sahi')
hiddenimports += collect_submodules('torch')
hiddenimports += collect_submodules('torchvision')
hiddenimports += collect_submodules('PIL')
hiddenimports += collect_submodules('cv2')
hiddenimports += ['torch._C', 'torch._C._fft']

# Collect data files
datas = []
datas += collect_data_files('ultralytics')
datas += collect_data_files('sahi')
datas += collect_data_files('torch')
datas += collect_data_files('torchvision')

# Add your model file - make sure path is correct
model_path = 'best.pt'
if os.path.exists(model_path):
    datas.append((model_path, '.'))
else:
    print(f"WARNING: Model file {model_path} not found!")

block_cipher = None

a = Analysis(
    ['app-ui.py'],
    pathex=[],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='truck-counter',
    debug=True,  # Enable debug to see more output
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,  # Enable console to see error messages
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)