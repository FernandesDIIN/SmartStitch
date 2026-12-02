# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_submodules

a = Analysis(
    ['SmartStitchGUI.py'],
    pathex=[],
    binaries=[],
    datas=[('gui/layout.ui', 'gui')],
    hiddenimports=['PIL.AvifImagePlugin', 'PIL._avif'] + collect_submodules('PIL', filter=lambda name: name.endswith('ImagePlugin')),
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, [],
    exclude_binaries=True,
    name='SmartStitch',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
)
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=True, name='SmartStitch')
