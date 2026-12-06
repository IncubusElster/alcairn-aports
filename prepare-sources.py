#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Materialize recipe inputs from pinned local Git objects."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import subprocess
import tempfile


def prepare(recipe, repositories):
    archives = re.findall(
        r"^([0-9a-f]{128})  ([a-z0-9-]+)-([0-9a-f]{40})\.tar$",
        recipe.read_text(), re.MULTILINE,
    )
    dependencies = {name: commit for _, name, commit in archives}
    for expected, name, commit in archives:
        repo = repositories / name
        if name != "alcairn-libs" and "alcairn-libs" in dependencies:
            submodule = subprocess.check_output(
                ["git", "-C", repo, "ls-tree", commit, "vendor/alcairn-libs"], text=True
            ).split()
            if submodule != ["160000", "commit", dependencies["alcairn-libs"], "vendor/alcairn-libs"]:
                raise ValueError(f"{recipe}: alcairn-libs pin differs from {name} gitlink")

        stem = f"{name}-{commit}"
        destination = recipe.parent / (stem + ".tar")
        with tempfile.TemporaryDirectory(dir=recipe.parent) as work:
            archive = Path(work) / destination.name
            subprocess.run(
                ["git", "-C", repo, "-c", "tar.umask=0022", "archive", "--format=tar",
                 f"--prefix={stem}/", "-o", archive, commit], check=True,
            )
            with archive.open("rb") as source:
                digest = hashlib.file_digest(source, "sha512").hexdigest()
            if digest != expected:
                raise ValueError(f"SHA-512 mismatch for {destination}")
            os.replace(archive, destination)
        print(f"{recipe.parent.name}: {destination.name}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repositories", type=Path, help="Directory containing the individual Git repositories")
    args = parser.parse_args()
    for recipe in sorted((Path(__file__).resolve().parent / "alcairn").glob("*/APKBUILD")):
        prepare(recipe, args.repositories.resolve())
