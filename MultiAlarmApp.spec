# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['F:\\alarm_app\\main.py'],
    pathex=[],
    binaries=[],
    datas=[('F:\\alarm_app\\icon.ico', '.'), ('F:\\alarm_app\\ui', 'ui'), ('F:\\alarm_app\\core', 'core'), ('F:\\alarm_app\\data', 'data')],
    hiddenimports=['PySide6.QtWidgets', 'PySide6.QtCore', 'PySide6.QtGui', 'pygame', 'pyttsx3'],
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
    a.binaries,
    a.datas,
    [],
    name='MultiAlarmApp',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['F:\\alarm_app\\icon.ico'],
)
