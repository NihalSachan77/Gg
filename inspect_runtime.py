#!/usr/bin/env python3
import importlib.util
import pathlib
import platform
import sys

ROOT = pathlib.Path(__file__).resolve().parent
print("GUILD GLORY VPS compatibility inspection")
print("=" * 44)
print("Python:", sys.version.split()[0])
print("Platform:", platform.platform())
print("Machine:", platform.machine())
print("Compiled engine files:")
for p in sorted((ROOT / "engine").glob("*.pyc")):
    print(" -", p.name)
print("APK app payload:")
for p in sorted((ROOT / "app_payload").glob("*.pyc")):
    print(" -", p.name)
print()
print("STATUS: inspection only; no application entry point is started.")
print("Reason: APK modules are Android-packaged Python 3.11 bytecode.")
print("Android bridge/runtime and native Android libraries need a proper Linux port.")
print("This tool intentionally does not bypass runtime, integrity, or license checks.")
