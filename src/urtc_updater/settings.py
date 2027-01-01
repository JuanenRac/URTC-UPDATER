# =============================================================================
# URTC-UPDATER - Persisted user settings: settings.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""Real, local persistence for the small set of choices this GUI should
remember across launches - real user request: the workspace root chosen
via "Browse" used to reset to `default_workspace_root()` (this repo's
own parent directory) on every single launch, with no way to keep a
different one. One JSON file in the user's own home directory, the same
real, simple mechanism `i18n.py`'s own language preference already used
(`~/.urtc_updater_lang.json`) - this module supersedes that file
with a single shared one holding every remembered preference, migrating
a pre-existing language-only file forward the first time it runs so an
already-configured language is never silently lost.
"""
from __future__ import annotations
from .updater_core import PROFILE as _PROFILE

import json
import os
from pathlib import Path
from typing import Any

from .common_gate import parse_mode as _parse_mode

#: One JSON file in the user's own home directory - holds every real,
#: remembered preference (`lang`, `workspace_root`, ...) as a single flat
#: object, read-modify-write on every save so setting one key never
#: clobbers another.
SETTINGS_PATH = Path.home() / f"{_PROFILE.file_prefix}_settings.json"

#: The old, language-only settings file `i18n.py` used before this
#: module existed - read once, as a migration source, if `SETTINGS_PATH`
#: itself has no `lang` key yet. Never written to again.
_LEGACY_LANG_PATH = Path.home() / f"{_PROFILE.file_prefix}_lang.json"


def load_settings() -> dict[str, Any]:
    """Every real, currently-saved preference. Returns `{}` on a missing
    file, unreadable JSON, or a non-object top level - never raises, same
    "a saved preference is a nice-to-have, not a hard dependency" spirit
    as `i18n.py`'s own original try/except."""
    try:
        raw = SETTINGS_PATH.read_text(encoding="utf-8-sig")   # an editor on Windows may add a byte-order mark
        data = json.loads(raw)
    except (OSError, ValueError, RecursionError):   # ValueError: not JSON, or not UTF-8 (another encoding, or cut inside a character)
        return {}
    return data if isinstance(data, dict) else {}


def trusted_keys_store(data: dict[str, Any] | None = None) -> tuple[dict[str, bytes], list[str]]:
    """(trust store, problems) from the saved settings: ``"trusted_keys": {"alias": "<public key, 64 hexadecimal digits>"}``. Public keys only; an entry that is
    not one is left out (so it is not trusted) and named in the problems, without its value."""
    from .urtc_pkg import record_signing

    return record_signing.trust_store_from_config(load_settings() if data is None else data)


def settings_state() -> str:
    """"missing" when there is no settings file, "ok" when it holds a JSON object, "corrupt" when it exists but cannot be read as one (truncated, not JSON, not an
    object). The signature policy treats "corrupt" as "signatures required": a damaged file must not silently turn a protection off."""
    try:
        raw = SETTINGS_PATH.read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        return "missing"
    except (OSError, UnicodeDecodeError):
        return "corrupt"
    try:
        data = json.loads(raw)
    except (ValueError, RecursionError):    # also a number with too many digits to read, or a text nested too deeply
        return "corrupt"
    return "ok" if isinstance(data, dict) else "corrupt"


def _write_atomically(data: dict[str, Any]) -> bool:
    # Written to a sibling file and swapped in, so a cut during the write
    # can never leave the saved preferences truncated.
    temporary = SETTINGS_PATH.with_name(SETTINGS_PATH.name + ".tmp")
    try:
        temporary.write_text(json.dumps(data, indent=2), encoding="utf-8")
        os.replace(temporary, SETTINGS_PATH)
    except OSError:
        try:
            temporary.unlink()
        except OSError:
            pass
        return False
    return True


def save_settings(**updates: Any) -> bool:
    """Merges `updates` into whatever is already saved and writes the
    real, combined result back - best-effort, matching `i18n.py`'s own
    non-fatal-on-failure convention (a read-only home directory or a
    permissions issue must never crash the GUI over a saved preference).
    Returns whether it was saved, so that whoever says "saved" can tell.

    A settings file that cannot be read is left alone: merging into the empty
    dictionary it reads as would erase the security options it may hold.
    """
    if settings_state() == "corrupt":
        return False
    current = load_settings()
    current.update(updates)
    return _write_atomically(current)


def replace_settings(data: dict[str, Any]) -> bool:
    """Writes `data` as the whole settings file. An unreadable file that was there is first kept next to it as `.corrupt`, so nothing a person wrote is lost."""
    if settings_state() == "corrupt":
        try:
            os.replace(SETTINGS_PATH, SETTINGS_PATH.with_name(SETTINGS_PATH.name + ".corrupt"))
        except OSError:
            pass
    return _write_atomically(data)


def get_saved_workspace_root() -> Path | None:
    """The real, previously chosen workspace root, only when it is still
    a real, existing directory on this machine - a saved path pointing
    at a since-deleted/renamed/unmounted location must never be silently
    handed to the rest of this tool as if it were still valid, which
    would make every real project inside it look "not installed"."""
    raw = load_settings().get("workspace_root")
    if not isinstance(raw, str) or not raw:
        return None
    path = Path(raw)
    return path if path.is_dir() else None


def save_workspace_root(path: Path) -> bool:
    return save_settings(workspace_root=str(path))


def get_saved_lang() -> str | None:
    """Real migration path: prefers the new shared settings file, and
    falls back to the legacy language-only file (never written again
    once this module exists) so an already-configured language survives
    the switch to this shared file instead of silently resetting to the
    OS locale/English on the next launch."""
    lang = load_settings().get("lang")
    if isinstance(lang, str) and lang:
        return lang
    try:
        raw = _LEGACY_LANG_PATH.read_text(encoding="utf-8-sig")
        data = json.loads(raw)
        legacy_lang = data.get("lang") if isinstance(data, dict) else None
    except (OSError, ValueError, AttributeError, RecursionError):
        return None
    return legacy_lang if isinstance(legacy_lang, str) and legacy_lang else None


def save_lang(lang: str) -> bool:
    return save_settings(lang=lang)


def saved_min_common_check() -> bool:
    """What the settings file says about the notice for `min_common`: on (the default) unless the saved mode is `off`. The environment variable is not looked at here: this is what the window shows and saves."""
    return _parse_mode(load_settings().get("min_common_check")) != "off"


def save_min_common_check(on: bool) -> bool:
    return save_settings(min_common_check="warn" if on else "off")


def min_common_mode() -> str:
    """What to do when a project asks for a newer shared contracts repository than the installed one: `warn` (the default) or `off`.
    The environment variable wins over the saved setting `min_common_check`; anything else is the default. It never holds an update back."""
    return _parse_mode(_PROFILE.env_text("MIN_COMMON") or load_settings().get("min_common_check"))
