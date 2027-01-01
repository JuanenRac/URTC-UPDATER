# =============================================================================
# URTC-UPDATER - What an update must not lose: preserve.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""An update replaces the folder of a project with a clone. This module holds what keeps that safe: what only exists in the folder (stashes,
unpushed branches, linked working copies, git settings and hooks, ``dist``), the local files changed while the build check ran, the programs
running from the folder, and the journal that puts a folder back after a cut between the two renames. Standard library only."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from . import links

#: The folder that holds the signed release packages of these projects: never a build artifact that may be thrown away.
KEPT_DIR = "dist"
JOURNAL_NAME = "urtc_updater_swap.json"
_GIT: dict = {"capture_output": True, "encoding": "utf-8", "errors": "replace", "check": False}
#: Settings of a checkout that git itself writes: they are not the person's and the new clone has its own.
_GIT_OWN_SETTINGS = ("core.repositoryformatversion", "core.filemode", "core.bare", "core.logallrefupdates", "core.symlinks", "core.ignorecase",
                     "core.precomposeunicode", "remote.", "branch.")


def _git(path: Path, *args: str) -> str:
    result = subprocess.run(["git", *args], cwd=str(path), **_GIT)
    if result.returncode != 0:
        raise OSError(f"git {' '.join(args)} failed in {path}: {result.stderr.strip()}")
    return result.stdout.strip()


def only_here(path: Path, candidate: str = "") -> list[str]:
    """What lives in the git data of ``path`` that a clone of it would not have: stashes, commits of branches that were never pushed, linked working
    copies. ``candidate`` is the commit about to be installed: what it already holds is not lost. Empty when there is nothing."""
    found: list[str] = []
    if _git(path, "stash", "list"):
        found.append("stash")
    args = ["rev-list", "--count", "--branches", "--not", "--remotes"]
    if candidate:
        args.append(candidate)
    if _git(path, *args) != "0":
        found.append("unpushed commits")
    if _git(path, "worktree", "list", "--porcelain").count("worktree ") > 1:
        found.append("linked working copies")
    return found


def carry_git_settings(old: Path, new: Path) -> None:
    """The settings and hooks the person added to the old checkout (``core.hooksPath``, an identity, their own hooks)."""
    for line in _git(old, "config", "--local", "--list").splitlines():
        key, _, value = line.partition("=")
        if key and not key.lower().startswith(_GIT_OWN_SETTINGS):
            _git(new, "config", "--add", key, value)
    hooks = old / ".git" / "hooks"
    if hooks.is_dir():
        for hook in hooks.iterdir():
            if hook.is_file() and hook.suffix != ".sample":
                (new / ".git" / "hooks").mkdir(parents=True, exist_ok=True)
                shutil.copy2(hook, new / ".git" / "hooks" / hook.name)


def carry_dist(old: Path, new: Path) -> None:
    """Every file of ``dist`` that the new checkout does not have."""
    source = old / KEPT_DIR
    if links.is_link(source):
        if not os.path.lexists(new / KEPT_DIR):
            links.make_again(source, new / KEPT_DIR)
        elif not links.is_link(new / KEPT_DIR):
            raise OSError(f"{KEPT_DIR} is a link and the new version has its own folder with that name")
        return
    if not source.is_dir():
        return
    for folder, _dirs, files in links.walk_without_links(source):
        for name in files:
            item = Path(folder) / name
            target = new / item.relative_to(old)
            if not target.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(item, target)


def holds_something_else(kept: Path, live: Path) -> bool:
    """True when a kept previous installation has something the installed folder does not: it is then never removed by the program."""
    source = kept / KEPT_DIR
    if source.is_dir() and not links.is_link(source):
        for folder, _dirs, files in links.walk_without_links(source):
            for name in files:
                if not (live / (Path(folder) / name).relative_to(kept)).exists():
                    return True
    if (kept / ".git").is_dir():
        try:
            stash = _git(kept, "stash", "list")
            branches = _git(kept, "for-each-ref", "--format=%(objectname)", "refs/heads").split()
        except OSError:
            return True
        if stash:
            return True
        for commit in branches:
            known = subprocess.run(["git", "cat-file", "-e", f"{commit}^{{commit}}"], cwd=str(live), **_GIT)
            if known.returncode != 0:
                return True
    return False


# ---- local files changed while the check ran ---------------------------------------------------------------------------
def stamps(root: Path, names: list[str]) -> dict[str, tuple[int, int]]:
    """``{relative file: (size, modification time)}`` of the files under ``names``."""
    found: dict[str, tuple[int, int]] = {}
    for name in names:
        item = root / name
        if links.linked_part(root, name) is not None:
            continue   # what is behind a link is not copied, so nothing of it has to be copied again
        files = (Path(folder) / f for folder, _dirs, all_files in links.walk_without_links(item) for f in all_files) if item.is_dir() else iter([item])
        for file in files:
            try:
                state = file.stat()
            except OSError:
                continue
            found[file.relative_to(root).as_posix()] = (state.st_size, state.st_mtime_ns)
    return found


def recopy_changed(old: Path, new: Path, before: dict[str, tuple[int, int]], after: dict[str, tuple[int, int]]) -> int:
    """Brings to ``new`` what changed in ``old`` between the two looks: rewritten or new files are copied, removed ones removed. Returns how many."""
    changed = [name for name, stamp in after.items() if before.get(name) != stamp]
    for name in changed:
        target = new / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(old / name, target)
    removed = [name for name in before if name not in after and not (old / name).exists() and (new / name).is_file()]
    for name in removed:
        (new / name).unlink()
    return len(changed) + len(removed)


# ---- programs running from the folder ----------------------------------------------------------------------------------
def running_from(path: Path) -> list[str]:
    """``"name (pid)"`` of the processes whose program, command line or (on Linux) working folder is inside ``path``. Best effort: a process the
    system does not let us see is not listed."""
    base = os.path.normcase(str(path.resolve()))
    own = {os.getpid(), os.getppid()}

    def inside(text: str) -> bool:
        low = os.path.normcase(text)
        position = low.find(base)
        return position >= 0 and low[position + len(base):position + len(base) + 1] in ("", os.sep, "/", '"', " ", "'", "\0")

    found: list[str] = []
    if sys.platform == "win32":
        command = "Get-CimInstance Win32_Process | Select-Object ProcessId,Name,ExecutablePath,CommandLine | ConvertTo-Json -Compress"
        try:
            listing = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", command], timeout=60,
                                     creationflags=subprocess.CREATE_NO_WINDOW, **_GIT)
            entries = json.loads(listing.stdout or "[]")
        except (OSError, ValueError, subprocess.TimeoutExpired):
            return []
        for entry in entries if isinstance(entries, list) else [entries]:
            if entry.get("ProcessId") not in own and any(inside(entry.get(k) or "") for k in ("ExecutablePath", "CommandLine")):
                found.append(f"{entry.get('Name')} ({entry.get('ProcessId')})")
        return found
    proc = Path("/proc")
    if not proc.is_dir():
        return []
    for item in proc.iterdir():
        if not item.name.isdigit() or int(item.name) in own:
            continue
        texts = []
        for link in ("cwd", "exe"):
            try:
                texts.append(os.readlink(item / link))
            except OSError:
                pass
        try:
            texts += (item / "cmdline").read_bytes().decode("utf-8", "replace").split("\0")
        except OSError:
            pass
        if any(inside(text) for text in texts):
            try:
                name = (item / "comm").read_text(encoding="utf-8").strip()
            except OSError:
                name = "?"
            found.append(f"{name} ({item.name})")
    return found


# ---- the journal of the two renames ------------------------------------------------------------------------------------
def _journal(workspace: Path) -> Path:
    return workspace / JOURNAL_NAME


def begin_swap(workspace: Path, path: Path, set_aside: Path, incoming: Path) -> None:
    """Written to disk before the first rename: ``path`` goes to ``set_aside`` and ``incoming`` takes its place."""
    temporary = _journal(workspace).with_suffix(".tmp")
    with open(temporary, "w", encoding="utf-8") as stream:
        json.dump({"path": path.name, "set_aside": set_aside.name, "incoming": incoming.name}, stream)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, _journal(workspace))


def end_swap(workspace: Path) -> None:
    try:
        _journal(workspace).unlink()
    except OSError:
        pass


def recover_swap(workspace: Path) -> list[str]:
    """After a cut between the two renames: the folder that was set aside goes back to its place, with its data. Nothing is deleted."""
    try:
        record = json.loads(_journal(workspace).read_text(encoding="utf-8"))
        names = [record["path"], record["set_aside"]]
    except (OSError, ValueError, KeyError, TypeError):
        return []
    if any(not isinstance(n, str) or n != Path(n).name or n in ("", "..") for n in names):
        return []
    path, set_aside = workspace / names[0], workspace / names[1]
    actions: list[str] = []
    if not path.exists() and set_aside.is_dir():
        try:
            set_aside.rename(path)
        except OSError:
            return []   # the journal stays, to be tried again
        actions.append(f"restored {path.name} from {set_aside.name}")
    end_swap(workspace)
    return actions
