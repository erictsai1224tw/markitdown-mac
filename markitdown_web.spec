# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_submodules, collect_data_files

# markitdown discovers converters dynamically; pull them all in explicitly.
hidden = collect_submodules("markitdown") + collect_submodules("markitdown.converters")
hidden += ["charset_normalizer"]
# Collect the app package itself; the launcher imports it absolutely.
hidden += collect_submodules("markitdown_web")
# magika ships an ONNX model + config as package data; MarkItDown() loads it
# on construction, so the bundle must include both the code and the data.
hidden += collect_submodules("magika")

datas = [
    ("src/markitdown_web/static/index.html", "markitdown_web/static"),
]
datas += collect_data_files("markitdown")
datas += collect_data_files("magika")

a = Analysis(
    ["app_launcher.py"],
    pathex=["src"],
    binaries=[],
    datas=datas,
    hiddenimports=hidden,
    hookspath=[],
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="MarkItDown",
    debug=False,
    strip=False,
    upx=False,
    console=False,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=False,
    name="MarkItDown",
)

app = BUNDLE(
    coll,
    name="MarkItDown.app",
    icon=None,
    bundle_identifier="com.markitdown.web",
    info_plist={
        "LSMinimumSystemVersion": "11.0",
        "NSHighResolutionCapable": True,
        "CFBundleName": "MarkItDown",
        "CFBundleDisplayName": "MarkItDown",
    },
)
