#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import re
import tempfile
import zipfile
from pathlib import Path
import xml.etree.ElementTree as ET

PROJECT = Path(__file__).resolve().parents[1]
RELEASES = PROJECT / "dist"
ROOT_NAME = "BionicModularity-French"
VERSION_RE = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+(?:-[0-9A-Za-z.-]+)?$")


def files_to_package():
    required = [
        PROJECT / "About" / "About.xml",
        PROJECT / "About" / "Preview.png",
        PROJECT / "README.md",
    ]
    required.extend(sorted((PROJECT / "Languages").rglob("*.xml")))
    for path in required:
        if not path.is_file() or path.is_symlink() or PROJECT not in path.resolve().parents:
            raise RuntimeError(f"Unsafe or missing package file: {path}")
    return required


def build(version: str):
    if not VERSION_RE.fullmatch(version):
        raise SystemExit("Version must be strict SemVer, e.g. 1.0.0")
    RELEASES.mkdir(parents=True, exist_ok=True)
    destination = RELEASES / f"{ROOT_NAME}-{version}.zip"
    members = files_to_package()
    with tempfile.NamedTemporaryFile(dir=RELEASES, suffix=".tmp", delete=False) as temporary:
        temporary_path = Path(temporary.name)
    try:
        with zipfile.ZipFile(temporary_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
            for source in members:
                relative = source.relative_to(PROJECT)
                info = zipfile.ZipInfo(f"{ROOT_NAME}/{relative.as_posix()}")
                info.date_time = (2026, 1, 1, 0, 0, 0)
                info.compress_type = zipfile.ZIP_DEFLATED
                info.create_system = 3
                info.external_attr = 0o100644 << 16
                archive.writestr(info, source.read_bytes(), compresslevel=9)
        with zipfile.ZipFile(temporary_path) as archive:
            if archive.testzip() is not None:
                raise RuntimeError("ZIP CRC validation failed")
            names = archive.namelist()
            if len(names) != len(members) or len(names) != len(set(names)):
                raise RuntimeError("ZIP member inventory mismatch")
            for name in names:
                if name.endswith(".xml"):
                    ET.fromstring(archive.read(name))
        temporary_path.replace(destination)
    finally:
        temporary_path.unlink(missing_ok=True)
    digest = hashlib.sha256(destination.read_bytes()).hexdigest()
    print(f"Archive: {destination}")
    print(f"Members: {len(members)}")
    print(f"SHA-256: {digest}")


if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        raise SystemExit("Usage: package.py VERSION")
    build(sys.argv[1])
