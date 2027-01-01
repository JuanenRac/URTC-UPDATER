# =============================================================================
# URTC-UPDATER - Linked files and folders of a checkout: links.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""A data folder that is a symbolic link or a Windows junction points somewhere else (another disk, say). Copying what is behind it would leave the
program writing into the copy from then on, so the link itself is made again. Standard library only."""
from __future__ import annotations

import os
import shutil
import stat
import sys
from pathlib import Path

_JUNCTION_TAG = 0xA0000003


def is_link(path: Path) -> bool:
    """A symbolic link or a junction, also a broken one."""
    try:
        state = os.lstat(path)
    except OSError:
        return False
    return stat.S_ISLNK(state.st_mode) or getattr(state, "st_reparse_tag", 0) == _JUNCTION_TAG


def linked_part(root: Path, relative: str) -> Path | None:
    """The first part of ``relative`` (as a path under ``root``) that is a link, as a relative path; None when there is none."""
    current = Path()
    for part in Path(relative).parts:
        current = current / part
        if is_link(root / current):
            return current
    return None


def make_again(source: Path, destination: Path) -> None:
    """A new link at ``destination`` with the same target as ``source``. Raises OSError when the system cannot make it."""
    target = os.readlink(source)
    destination.parent.mkdir(parents=True, exist_ok=True)
    if sys.platform == "win32" and os.lstat(source).st_reparse_tag == _JUNCTION_TAG:
        import _winapi

        _winapi.CreateJunction(target.removeprefix("\\\\?\\"), str(destination))
        return
    os.symlink(target, destination, target_is_directory=source.is_dir())


def copy_keeping_links(source: Path, destination: Path) -> None:
    """Copies a file or a folder; a link found on the way stays a link to the same place."""
    if is_link(source):
        if not os.path.lexists(destination):
            make_again(source, destination)
        return
    if source.is_dir():
        destination.mkdir(parents=True, exist_ok=True)
        for child in source.iterdir():
            copy_keeping_links(child, destination / child.name)
        return
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)


def walk_without_links(root: Path):
    """``os.walk`` that does not go into links, junctions included."""
    for folder, directories, files in os.walk(root):
        directories[:] = [name for name in directories if not is_link(Path(folder) / name)]
        yield folder, directories, files
