# =============================================================================
# URTC-UPDATER - src/urtc_updater/evidence.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""One line of evidence for every install or update attempt: which project,
what was installed before, what is installed now, at which commit, and
whether the attempt succeeded. Appended to a JSON-lines file in the
workspace, so a failed or interrupted attempt leaves a trace and a
successful one can be checked later. Recording never raises: a problem
writing the record must not turn a good update into a failed one.

Every line also carries the hash of the line before it and its own hash, so
the file can be exported and later checked for edited, removed or reordered
lines with `verify_chain()`."""
from __future__ import annotations

import getpass
import hashlib
import json
import logging
import platform
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from . import __version__
from .updater_core import PROFILE as _PROFILE

EVIDENCE_DIRECTORY = _PROFILE.state_directory
EVIDENCE_FILE = "evidence.jsonl"


def _line_hash(previous_hash: str, line: dict[str, Any]) -> str:
    body = json.dumps({k: v for k, v in line.items() if k not in ("hash", "previousHash")}, sort_keys=True)
    return hashlib.sha256((previous_hash + body).encode("utf-8")).hexdigest()


def _parse_line(raw: str) -> dict[str, Any] | None:
    """The object a line of the file holds, or None for a damaged line: not JSON, nested too deeply, not an object, or with half of a Unicode pair."""
    try:
        line = json.loads(raw)
        json.dumps(line, ensure_ascii=False).encode("utf-8")
    except (ValueError, RecursionError):
        return None
    return line if isinstance(line, dict) else None


def _raw_lines(path: Path) -> list[str]:
    """The lines that hold something. A damaged byte spoils its line, not the file."""
    return [l for l in path.read_text(encoding="utf-8", errors="replace").splitlines() if l.strip()]


def _last_hash(path: Path) -> str:
    """The hash the next line must chain to: the last line's own hash, or for
    a file written before lines were chained, the hash of that raw line."""
    try:
        lines = _raw_lines(path)
    except OSError:
        return ""
    if not lines:
        return ""
    recorded = (_parse_line(lines[-1]) or {}).get("hash")
    return recorded if isinstance(recorded, str) and recorded else hashlib.sha256(lines[-1].encode("utf-8")).hexdigest()


def installed_state(project_path: Path) -> dict[str, str | None]:
    """The version and commit of what is installed at `project_path`, or None for each when unknown."""
    version = commit = None
    manifest = project_path / _PROFILE.manifest_file
    try:
        data = json.loads(manifest.read_text(encoding="utf-8"))
        version = data.get("version") if isinstance(data, dict) else None
    except (OSError, ValueError):
        pass
    try:
        completed = subprocess.run(
            ["git", "-C", str(project_path), "rev-parse", "HEAD"],
            capture_output=True, text=True, timeout=15, check=False,
        )
        if completed.returncode == 0:
            commit = completed.stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        pass
    return {"version": version, "commit": commit}


def _current_user() -> str:
    try:
        return getpass.getuser()
    except (OSError, KeyError, ImportError):
        return ""


def record_attempt(
    workspace_root: Path,
    *,
    project: str,
    before: dict[str, Any],
    after: dict[str, Any],
    ok: bool,
    message: str,
) -> Path | None:
    """Append one attempt to the evidence file; returns its path, or None if it could not be written."""
    line: dict[str, Any] = {
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "updaterVersion": __version__,
        "host": platform.node(),
        "user": _current_user(),
        "project": project,
        "ok": ok,
        "versionBefore": before.get("version"),
        "commitBefore": before.get("commit"),
        "versionAfter": after.get("version"),
        "commitAfter": after.get("commit"),
        "message": message[:500],
    }
    try:
        directory = workspace_root / EVIDENCE_DIRECTORY
        directory.mkdir(parents=True, exist_ok=True)
        path = directory / EVIDENCE_FILE
        line["previousHash"] = _last_hash(path)
        line["hash"] = _line_hash(line["previousHash"], line)
        with path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(line, sort_keys=True) + "\n")
        return path
    except OSError as error:
        # The attempt is still reported to the person; only the evidence file could not be written, and that is said instead of passing unnoticed.
        logging.getLogger(__name__).warning("the evidence of the attempt on %s could not be written: %s", project, error)
        return None


def read_attempts(workspace_root: Path) -> list[dict[str, Any]]:
    path = workspace_root / EVIDENCE_DIRECTORY / EVIDENCE_FILE
    try:
        lines = _raw_lines(path)
    except OSError:
        return []
    return [line for line in map(_parse_line, lines) if line is not None]    # a damaged line is left out; verify_chain names it


def verify_chain(workspace_root: Path) -> list[str]:
    """The problems found in the evidence file's hash chain (empty when it is
    intact). Lines written before chaining existed are accepted as they are;
    from the first chained line on, every line must carry the hash of the
    one before it and match its own content."""
    path = workspace_root / EVIDENCE_DIRECTORY / EVIDENCE_FILE
    try:
        raw_lines = _raw_lines(path)
    except OSError:
        return []
    problems: list[str] = []
    previous = ""
    chained = False
    for number, raw in enumerate(raw_lines, start=1):
        line = _parse_line(raw)
        if line is None:
            problems.append(f"line {number}: not valid JSON")
            previous = hashlib.sha256(raw.encode("utf-8")).hexdigest()
            continue
        recorded = line.get("hash")
        if not isinstance(recorded, str):
            if chained:
                problems.append(f"line {number}: missing hash")
            previous = hashlib.sha256(raw.encode("utf-8")).hexdigest()
            continue
        chained = True
        if line.get("previousHash") != previous:
            problems.append(f"line {number}: does not follow the previous line (a line was removed, added or reordered)")
        if _line_hash(str(line.get("previousHash", "")), line) != recorded:
            problems.append(f"line {number}: content does not match its hash (edited)")
        previous = recorded
    return problems


def export_evidence(workspace_root: Path, destination: Path) -> Path:
    """Writes the evidence as one JSON document - the entries plus whether
    the chain verified - for keeping with a production record."""
    problems = verify_chain(workspace_root)
    document = {
        "exportedBy": f"urtc-updater {__version__}",
        "workspace": str(workspace_root),
        "chainIntact": not problems,
        "problems": problems,
        "entries": read_attempts(workspace_root),
    }
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(document, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return destination

def export_common(workspace_root: Path, destination: Path, sign: bool = False, key_file: str = "") -> tuple[int, int]:
    """Writes the attempts as ``urtc-evidence/1`` records, one JSON document per line, the shape the flasher and the tester use for theirs.

    Returns how many records were written and how many lines were left out because they do not fit the shape (a line written by a very old
    version without a time, for example). The hash chain of the evidence file itself stays where it is: this is a second view, not a replacement.

    With ``sign`` every record carries the Ed25519 signature of the key of the user (``key_file``, else the default of the family): the digest shows the record
    was not edited, the signature shows whose key wrote it, and anybody with the public key can check the file offline (``evidence --verify FILE``). If the key
    cannot be read or made nothing is written (``ValueError``, naming the file of the key and never its content), so an unsigned file never passes for a signed one.
    """
    from .urtc_pkg import evidence as common

    seed = None
    if sign:
        from .urtc_pkg import record_signing

        try:
            seed = record_signing.load_seed(key_file or None)
        except (record_signing.SigningError, OSError) as exc:
            raise ValueError(f"the evidence could not be signed: {exc}") from exc
    lines: list[str] = []
    skipped = 0
    for entry in read_attempts(workspace_root):
        try:
            record = common.from_updater_line(entry)
            if seed is not None:
                try:
                    record = record_signing.sign_evidence(record, seed)
                except record_signing.SigningError as exc:
                    raise RuntimeError(str(exc)) from exc
            lines.append(json.dumps(record, sort_keys=True, ensure_ascii=False))
        except (ValueError, TypeError, AttributeError):
            skipped += 1
        except RuntimeError as exc:
            raise ValueError(f"the evidence could not be signed: {exc}") from exc
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text("".join(line + "\n" for line in lines), encoding="utf-8")
    return len(lines), skipped
