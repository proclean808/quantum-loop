"""LoopedIn Plugin Play — Jonathan Behrendt, PlatFormula.One.
Offline package validation; no execution of untrusted plugin code.
"""
import argparse
import json
import zipfile
from pathlib import PurePosixPath

def validate(path):
    with zipfile.ZipFile(path) as z:
        entries = z.infolist()
        if len(entries) > 2000 or sum(e.file_size for e in entries) > 50_000_000:
            raise ValueError("Package exceeds limits")
        names = set()
        for e in entries:
            p = PurePosixPath(e.filename)
            if p.is_absolute() or ".." in p.parts or "\\" in e.filename or e.filename in names or (e.external_attr >> 16) & 0o170000 == 0o120000:
                raise ValueError("Unsafe or duplicate archive entry")
            names.add(e.filename)
        manifest = ".codex-plugin/plugin.json"
        if manifest not in names:
            raise ValueError("Missing plugin manifest")
        if z.getinfo(manifest).file_size > 100_000:
            raise ValueError("Manifest exceeds limits")
        m = json.loads(z.read(manifest))
        if not isinstance(m, dict) or not isinstance(m.get("name"), str) or not m["name"].strip():
            raise ValueError("Invalid plugin name")
        return {"name": m["name"], "version": m.get("version"), "archive_validated": True, "runtime_verified": False, "public_listing_verified": False}

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("package")
    args = p.parse_args()
    try:
        print(json.dumps(validate(args.package), indent=2))
    except (OSError, ValueError, RuntimeError, zipfile.BadZipFile) as e:
        p.exit(1, f"Validation failed: {e}\n")
