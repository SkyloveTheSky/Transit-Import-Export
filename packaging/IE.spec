# -*- mode: python ; coding: utf-8 -*-
"""Construit IE.exe. À lancer sur Windows avec PyInstaller."""

import os

from PyInstaller.utils.hooks import collect_data_files, collect_submodules

root = os.path.abspath(os.path.join(SPECPATH, ".."))
src = os.path.join(root, "src")

datas = [
    (os.path.join(src, "utils", "translations.json"), "utils"),
]
datas += collect_data_files("reportlab")

hiddenimports = collect_submodules("reportlab") + [
    "PyQt5.QtSvg",
    "PyQt5.QtPrintSupport",
    "Views.importation_maritime",
    "Views.importation_aerienne",
    "Views.exportation_maritime",
    "Views.exportation_aerienne",
    "Views.base_traitement_form",
    "Views.traitement_form_builder",
    "utils.dossier_save",
    "utils.paths",
]

a = Analysis(
    [os.path.join(src, "Main.py")],
    pathex=[src],
    binaries=[],
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["pytest", "pygments"],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=None,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=None)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name="IE",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
