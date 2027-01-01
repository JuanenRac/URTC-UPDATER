# =============================================================================
# URTC-UPDATER - Commands with a time limit and a way to stop: process.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""git and the build checks can hang (a silent server, a script that waits for a key). Every one of them runs here: with a time limit, stoppable from
the window, with git told never to ask for a password, and with the whole tree of processes it started ended together. Standard library only.

The limits come from the settings ``git_timeout_seconds`` and ``build_timeout_seconds`` (or ``URTC_UPDATER_GIT_TIMEOUT`` and
``URTC_UPDATER_BUILD_TIMEOUT``); a value that is not a positive whole number means the default."""
from __future__ import annotations

import os
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any

from . import settings
from .updater_core import PROFILE as _PROFILE

DEFAULT_GIT_TIMEOUT_S = 900
DEFAULT_BUILD_TIMEOUT_S = 3600

#: Set by the Cancel button of the window; whoever starts an operation clears it first.
cancel_requested = threading.Event()


class Stopped(Exception):
    """The command was ended by this program: ``reason`` is "timed_out" or "cancelled"."""

    def __init__(self, reason: str, seconds: int = 0) -> None:
        super().__init__(reason)
        self.reason = reason
        self.seconds = seconds


def _limit(environment_name: str, setting: str, default: int) -> int:
    for raw in (_PROFILE.env_text(environment_name), settings.load_settings().get(setting)):
        if isinstance(raw, str) and raw.strip().isascii() and raw.strip().isdigit():
            raw = int(raw.strip())
        if isinstance(raw, int) and not isinstance(raw, bool) and raw > 0:
            return raw
    return default


def time_limit(cmd: list[str]) -> int:
    if cmd and cmd[0] == "git":
        return _limit("GIT_TIMEOUT", "git_timeout_seconds", DEFAULT_GIT_TIMEOUT_S)
    return _limit("BUILD_TIMEOUT", "build_timeout_seconds", DEFAULT_BUILD_TIMEOUT_S)


def _end_tree(process: subprocess.Popen) -> None:
    """Ends the process this program started and everything it started in turn."""
    try:
        if sys.platform == "win32":
            subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"], capture_output=True, check=False, creationflags=subprocess.CREATE_NO_WINDOW)
        else:
            os.killpg(process.pid, signal.SIGKILL)
    except OSError:
        pass
    try:
        process.kill()
    except OSError:
        pass


def run(
    cmd: list[str],
    cwd: Path,
    *,
    env: dict[str, str] | None = None,
    cancellable: bool = True,
    show: bool = False,
    **options: Any,
) -> subprocess.CompletedProcess[str]:
    """``subprocess.run`` with the limit of ``cmd``. ``show`` prints the output as it comes and keeps it. Raises ``Stopped`` when the command is ended
    for its time or by the Cancel button (``cancellable`` False: a step that must not be left half done)."""
    if cancellable and cancel_requested.is_set():
        raise Stopped("cancelled")
    environment = dict(os.environ if env is None else env)
    environment["GIT_TERMINAL_PROMPT"] = "0"
    text_input = options.pop("input", None)
    if options.pop("capture_output", False):
        options.update({"stdout": subprocess.PIPE, "stderr": subprocess.PIPE})
    if show:
        options.update({"stdout": subprocess.PIPE, "stderr": subprocess.STDOUT, "encoding": "utf-8", "errors": "replace"})
    if text_input is not None:
        options["stdin"] = subprocess.PIPE
    if sys.platform != "win32":
        options["start_new_session"] = True   # its own group, so the whole tree can be ended
    seconds = time_limit(cmd)
    process = subprocess.Popen(cmd, cwd=str(cwd), env=environment, **options)
    finished = threading.Event()
    stopped: list[str] = []

    def watch() -> None:
        deadline = time.monotonic() + seconds
        while not finished.wait(0.1):
            reason = "cancelled" if cancellable and cancel_requested.is_set() else "timed_out" if time.monotonic() >= deadline else ""
            if reason:
                stopped.append(reason)
                _end_tree(process)
                return

    watcher = threading.Thread(target=watch, daemon=True)
    watcher.start()
    try:
        if show:
            lines = []
            assert process.stdout is not None
            for line in process.stdout:
                sys.stdout.write(line)
                sys.stdout.flush()
                lines.append(line)
            process.wait()
            out, err = "".join(lines), ""
        else:
            out, err = process.communicate(text_input)
    except BaseException:
        _end_tree(process)   # Ctrl+C: on Linux the group of the child does not receive it by itself
        raise
    finally:
        finished.set()
        watcher.join()
        for stream in (process.stdin, process.stdout, process.stderr):
            if stream is not None:
                try:
                    stream.close()
                except OSError:
                    pass
    if stopped:
        raise Stopped(stopped[0], seconds)
    return subprocess.CompletedProcess(cmd, process.returncode, out, err)
