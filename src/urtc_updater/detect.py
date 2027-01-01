# =============================================================================
# URTC-UPDATER - Local installation detection: detect.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
#
# "Which ecosystem repositories are actually checked out on this machine?"
# Discovery reads repository-owned manifests; it never contains a fixed
# project list.
# =============================================================================
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from .project_manifest import MANIFEST_FILE, ManifestValidationError, parse_manifest
from .registry import ProjectEntry, entry_from_manifest
from .version_parse import Version


#: Folders the updater itself creates next to a checkout (hidden staging
#: clones and the kept previous installation, `<name>.backup-<8 hex>`):
#: they carry a copy of a project's manifest under a different folder name,
#: so they are never projects of their own.
_BACKUP_NAME = re.compile(r"\.backup-[0-9a-f]{8}\Z")    # \Z, not $: "$" also accepts a final line break


def is_updater_leftover(folder_name: str) -> bool:
    return folder_name.startswith(".") or _BACKUP_NAME.search(folder_name) is not None


@dataclass
class LocalStatus:
    entry: ProjectEntry
    #: Absolute path this project would live at under the scanned workspace root.
    path: Path
    #: True if `path` exists as a directory - independent of whether a
    #: version could actually be parsed out of it (a checkout mid-clone, or
    #: one whose version file got renamed upstream, still "exists").
    installed: bool
    #: None when not installed, or installed but the version file wasn't
    #: found/didn't match `entry.pattern` - callers show "unknown" for that,
    #: never a crash.
    version: Version | None
    #: Why the manifest of an installed folder cannot be read; None when it can.
    problem: str | None = None


@dataclass(frozen=True)
class LocalDiscovery:
    """Repository-owned local projects discovered without a fixed registry list."""

    projects: tuple[LocalStatus, ...]
    errors: tuple[str, ...]
    #: The folders with a manifest that cannot be read: installed, but not a project anything can be built from until it is repaired.
    broken: tuple[LocalStatus, ...] = ()


def discover_workspace(workspace_root: Path) -> LocalDiscovery:
    """Discover local URTC repositories by their root manifest.

    A folder name alone is never enough to join the ecosystem. This prevents
    unrelated local folders from being mistaken for an installable project.
    """
    projects: list[LocalStatus] = []
    errors: list[str] = []
    broken: list[LocalStatus] = []
    if not workspace_root.is_dir():
        return LocalDiscovery(projects=(), errors=(f"workspace does not exist: {workspace_root}",))

    for project_path in sorted(workspace_root.iterdir(), key=lambda path: path.name.casefold()):
        if not project_path.is_dir() or is_updater_leftover(project_path.name):
            continue
        manifest_path = project_path / MANIFEST_FILE
        if not manifest_path.is_file():
            continue
        try:
            manifest = parse_manifest(manifest_path.read_text(encoding="utf-8"), expected_name=project_path.name)
        except (OSError, UnicodeDecodeError, ManifestValidationError) as exc:
            errors.append(f"{project_path.name}: invalid manifest: {exc}")
            stub = ProjectEntry(project_path.name, "?", "", "")
            broken.append(LocalStatus(entry=stub, path=project_path, installed=True, version=None, problem=str(exc)))
            continue
        entry = entry_from_manifest(manifest)
        projects.append(
            LocalStatus(
                entry=entry,
                path=project_path,
                installed=True,
                version=Version.from_string(manifest.version),
            )
        )

    return LocalDiscovery(projects=tuple(projects), errors=tuple(errors), broken=tuple(broken))


def scan_workspace(workspace_root: Path) -> list[LocalStatus]:
    """Compatibility alias for manifest-only local discovery."""
    return list(discover_workspace(workspace_root).projects)
