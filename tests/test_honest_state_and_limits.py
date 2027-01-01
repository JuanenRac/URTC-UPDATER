# =============================================================================
# URTC-UPDATER - tests/test_honest_state_and_limits.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""The program says what it knows and nothing more ("saved", "up to date", "installed"), nothing hangs for ever, and an update never writes over
what is the person's: ignored files and linked folders."""
from __future__ import annotations

import os
import subprocess
import sys
import threading
import time
from argparse import Namespace
from pathlib import Path

import pytest
from repo_helpers import NAME, entry, git, make_remote, manifest_text

from urtc_updater import commits, i18n, install, links, main as main_module, process, security, settings
from urtc_updater.detect import discover_workspace
from urtc_updater.github_client import RemoteStatus
from urtc_updater.version_parse import Version


def _github(version: str):
    return lambda entries: {e.name: RemoteStatus(entry=e, version=Version.from_string(version)) for e in entries}


def _check(workspace: Path, **extra) -> Namespace:
    values = {"workspace": str(workspace), "notify": False, "quiet": False, "profile": None}
    values.update(extra)
    return Namespace(**values)


def _point_at(monkeypatch, remote) -> None:
    monkeypatch.setattr(install, "github_repo_url", lambda _entry: str(remote.bare))


@pytest.fixture(autouse=True)
def _nothing_is_cancelled():
    process.cancel_requested.clear()
    yield
    process.cancel_requested.clear()


def _build_script(folder: Path, posix: str, windows: str) -> None:
    (folder / "build-test.sh").write_text("#!/bin/sh\n" + posix + "\n", encoding="utf-8", newline="\n")
    (folder / "build-test.bat").write_text("@echo off\r\n" + windows + "\r\n", encoding="utf-8", newline="")


# --- a first installation that does not pass is not installed ---------------------------------------------------------

def test_a_declined_first_installation_leaves_nothing(tmp_path: Path, monkeypatch):
    remote = make_remote(tmp_path, clone=False)
    _point_at(monkeypatch, remote)
    monkeypatch.setenv(security.ENV_CONFIRM_BUILD, "1")

    with security.confirmer(lambda request: False):
        results = install.install_or_update(entry(), remote.workspace)

    assert not results[-1].ok and not remote.checkout.exists()
    assert not [p for p in remote.workspace.iterdir() if ".clone-" in p.name]


def test_a_first_installation_whose_check_fails_leaves_nothing(tmp_path: Path, monkeypatch):
    remote = make_remote(tmp_path, clone=False)
    _point_at(monkeypatch, remote)
    _build_script(remote.seed, "exit 3", "exit /b 3")
    remote.push("1.0.1", "a check that fails")

    results = install.install_or_update(entry(), remote.workspace)

    assert not results[-1].ok and not remote.checkout.exists()


def test_with_the_factory_settings_a_signed_release_installs_and_updates_a_project_that_cannot_build_here(tmp_path: Path, monkeypatch):
    remote = make_remote(tmp_path, clone=False)
    _point_at(monkeypatch, remote)
    key = tmp_path / "signing_key"
    subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(key)], check=True)
    allowed = tmp_path / "allowed_signers"
    allowed.write_text("contract@example.invalid " + (tmp_path / "signing_key.pub").read_text(), encoding="utf-8")
    for name, value in (("gpg.format", "ssh"), ("user.signingkey", str(key))):
        git("config", name, value, cwd=remote.seed)
    _build_script(remote.seed, "echo BUILD_TEST=SKIPPED local builds are off\nexit 2", "echo BUILD_TEST=SKIPPED local builds are off\r\nexit /b 1")

    def release(version: str) -> None:
        remote.push(version, f"release {version}")   # the commit itself is not signed, like a merge made by somebody else
        git("tag", "-s", f"v{version}", "-m", "release", cwd=remote.seed)
        git("push", "origin", f"v{version}", cwd=remote.seed)

    monkeypatch.delenv("URTC_UPDATER_REQUIRE_SIGNED")   # the values the program ships with
    monkeypatch.delenv("URTC_UPDATER_CONFIRM_BUILD")
    monkeypatch.setenv("URTC_UPDATER_ALLOWED_SIGNERS", str(allowed))
    release("1.0.1")

    with security.confirmer(lambda request: True):
        refused = install.install_or_update(entry(), remote.workspace)
        assert not refused[-1].ok and not remote.checkout.exists()
        settings.save_settings(validation_unavailable="accept")
        installed = install.install_or_update(entry(), remote.workspace)
        assert all(r.ok for r in installed), [str(r.message) for r in installed]
        release("1.1.0")
        updated = install.install_or_update(entry(), remote.workspace)

    assert all(r.ok for r in updated), [str(r.message) for r in updated]
    assert '"1.1.0"' in (remote.checkout / "urtc.project.json").read_text(encoding="utf-8")


# --- "up to date" only when GitHub was asked --------------------------------------------------------------------------

def test_check_without_an_answer_from_github_names_the_projects_and_does_not_say_up_to_date(tmp_path: Path, monkeypatch, capsys):
    remote = make_remote(tmp_path)
    monkeypatch.setattr(main_module, "fetch_all", lambda entries: {e.name: RemoteStatus(entry=e, version=None, error="network error") for e in entries})

    code = main_module.cmd_check(_check(remote.workspace))

    output = capsys.readouterr().out
    assert code == main_module.EXIT_CHECK_INCOMPLETE and code not in (0, 10)
    assert NAME in output and "network error" in output and "up to date" not in output


def test_the_same_version_with_commits_that_cannot_be_compared_is_not_up_to_date(tmp_path: Path, monkeypatch, capsys):
    remote = make_remote(tmp_path)
    git("remote", "set-url", "origin", str(tmp_path / "gone.git"), cwd=remote.checkout)
    monkeypatch.setattr(main_module, "fetch_all", _github("1.0.0"))

    assert main_module.cmd_check(_check(remote.workspace)) == main_module.EXIT_CHECK_INCOMPLETE
    assert "could not be compared" in capsys.readouterr().out
    (local,) = discover_workspace(remote.workspace).projects
    assert main_module._state_label(local, _github("1.0.0")([local.entry])[NAME], commits.UNKNOWN) == "same version, commits not checked"


# --- a damaged manifest is shown --------------------------------------------------------------------------------------

def test_a_folder_with_a_damaged_manifest_is_listed(tmp_path: Path, capsys):
    (tmp_path / "URTC-BROKEN").mkdir()
    (tmp_path / "URTC-BROKEN" / "urtc.project.json").write_text("{", encoding="utf-8")

    found = discover_workspace(tmp_path)
    assert [s.entry.name for s in found.broken] == ["URTC-BROKEN"] and found.broken[0].installed

    args = Namespace(workspace=str(tmp_path), offline=True, json=False, notes=False, profile=None)
    assert main_module.cmd_status(args) == 0
    output = capsys.readouterr().out
    assert "URTC-BROKEN" in output and "manifest unreadable" in output


# --- "saved" only when it was saved -----------------------------------------------------------------------------------

def test_security_says_not_saved_when_the_file_cannot_be_written(tmp_path: Path, monkeypatch, capsys):
    monkeypatch.setattr(settings, "SETTINGS_PATH", tmp_path / "no such folder" / "settings.json")

    code = main_module.cmd_security(Namespace(require_signed="on", confirm_build="on", yes=False))

    printed = capsys.readouterr()
    assert code != 0 and "NOT saved" in printed.err and "Saved:" not in printed.out
    assert settings.save_settings(lang="es") is False


def test_the_firmware_option_says_not_saved_when_the_file_cannot_be_written(tmp_path: Path, monkeypatch, capsys):
    from urtc_updater import firmware_sync

    monkeypatch.setattr(settings, "SETTINGS_PATH", tmp_path / "no such folder" / "settings.json")

    assert firmware_sync.cmd_sync(Namespace(option="on")) != 0
    assert "is now" not in capsys.readouterr().out


# --- the factory values are described as they are ---------------------------------------------------------------------

def test_the_help_and_the_architecture_drawing_do_not_say_the_protections_are_off():
    root = Path(__file__).resolve().parent.parent
    help_text = next(a for a in main_module.build_parser()._subparsers._group_actions[0]._choices_actions if a.dest == "security").help
    assert "off by default" not in help_text
    for relative in ("docs/architecture.json", "images/architecture.svg"):
        assert "the build: off by default" not in (root / relative).read_text(encoding="utf-8").lower(), relative
    assert security.saved_require_signed() and security.saved_confirm_build()


def test_every_language_words_the_new_texts():
    for code, _label in i18n.LANGUAGES:
        for key in ("state_commits_unchecked", "inst_timed_out", "inst_local_file_clash", "settings_not_saved"):
            assert i18n.t(code, key) != key, (code, key)
            assert code == "en" or i18n.t(code, key) != i18n.t("en", key), (code, key)


# --- nothing hangs for ever -------------------------------------------------------------------------------------------

def _slow(folder: Path) -> None:
    _build_script(folder, "sleep 60", f'"{sys.executable}" -c "import time; time.sleep(60)"')


def test_a_build_check_that_never_ends_is_stopped_and_the_installation_stays(tmp_path: Path, monkeypatch):
    remote = make_remote(tmp_path)
    _point_at(monkeypatch, remote)
    head = git("rev-parse", "HEAD", cwd=remote.checkout)
    _slow(remote.seed)
    remote.push("1.1.0", "a check that hangs")
    monkeypatch.setenv("URTC_UPDATER_BUILD_TIMEOUT", "3")
    began = time.monotonic()

    (result,) = install.install_or_update(entry(), remote.workspace)

    assert time.monotonic() - began < 40
    assert not result.ok and result.message.code == "timed_out", result.message
    assert git("rev-parse", "HEAD", cwd=remote.checkout) == head
    assert not [p for p in remote.workspace.iterdir() if ".update-" in p.name]


def test_cancel_stops_the_build_check(tmp_path: Path):
    _slow(tmp_path)
    timer = threading.Timer(2, process.cancel_requested.set)
    timer.start()
    began = time.monotonic()
    try:
        with pytest.raises(install.InstallError) as stopped:
            install._run_build_script_at(tmp_path)
    finally:
        timer.cancel()
    assert time.monotonic() - began < 40 and stopped.value.args[0].code == "cancelled"


def test_git_is_never_left_asking_for_a_password(monkeypatch):
    seen = process.run([sys.executable, "-c", "import os; print(os.environ.get('GIT_TERMINAL_PROMPT'))"], Path.cwd(), capture_output=True, text=True)
    assert seen.stdout.strip() == "0"


# --- what is the person's is not written over -------------------------------------------------------------------------

def test_an_ignored_local_file_the_new_version_brings_stops_the_update(tmp_path: Path, monkeypatch):
    remote = make_remote(tmp_path, clone=False)
    remote.push("1.0.0", "ignore the settings", {".gitignore": "config.json\n"})
    git("clone", str(remote.bare), str(remote.checkout), cwd=tmp_path)
    _point_at(monkeypatch, remote)
    (remote.checkout / "config.json").write_text("MINE", encoding="utf-8")
    (remote.seed / "config.json").write_text("FACTORY", encoding="utf-8")
    git("add", "-f", "config.json", cwd=remote.seed)
    remote.push("1.1.0", "the settings are now part of the project")

    for verify_build in (True, False):
        result = install.clone_or_pull(entry(), remote.workspace, verify_build=verify_build)
        assert not result.ok and result.message.code == "local_file_clash" and "config.json" in result.message, result.message
        assert (remote.checkout / "config.json").read_text(encoding="utf-8") == "MINE"


def _link_folder(target: Path, link: Path) -> None:
    if os.name == "nt":
        import _winapi

        _winapi.CreateJunction(str(target), str(link))
    else:
        os.symlink(target, link, target_is_directory=True)


def test_a_linked_data_folder_is_still_a_link_after_an_update(tmp_path: Path, monkeypatch):
    remote = make_remote(tmp_path)
    _point_at(monkeypatch, remote)
    outside = tmp_path / "other disk"
    outside.mkdir()
    (outside / "record.txt").write_text("v1", encoding="utf-8")
    _link_folder(outside, remote.checkout / "data")
    remote.push("1.1.0", "next")

    result = install.clone_or_pull(entry(), remote.workspace)

    assert result.ok, result.message
    assert links.is_link(remote.checkout / "data")
    (remote.checkout / "data" / "record.txt").write_text("v2", encoding="utf-8")
    assert (outside / "record.txt").read_text(encoding="utf-8") == "v2"


# --- the window -------------------------------------------------------------------------------------------------------

@pytest.fixture
def window(tmp_path: Path, monkeypatch):
    pytest.importorskip("PySide6")
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtCore import QCoreApplication

    from urtc_updater import qt_gui

    application = QCoreApplication.instance() or QCoreApplication([])
    monkeypatch.setattr(qt_gui, "discover_remote_projects", lambda: (_ for _ in ()).throw(RuntimeError("offline in tests")))
    monkeypatch.setattr(qt_gui, "fetch_all", lambda entries: {})
    workspace = tmp_path / "workspace"
    for name in (NAME, "URTC-COMMON"):
        (workspace / name).mkdir(parents=True)
        (workspace / name / "urtc.project.json").write_text(manifest_text("1.0.0", name), encoding="utf-8")
    bridge = qt_gui.UpdaterBridge(workspace)
    _settle(application, bridge)
    yield qt_gui, bridge, application
    _settle(application, bridge)


def _settle(application, bridge) -> None:
    end = time.monotonic() + 20
    while time.monotonic() < end:
        application.processEvents()
        if not bridge.busy:
            return
        time.sleep(0.02)


def test_the_notes_are_a_property_that_follows_the_selection_and_the_language(window):
    _, bridge, _ = window
    assert bridge.property("notes") == bridge.text("note_default")
    changes = []
    bridge.selectionChanged.connect(lambda: changes.append(bridge.property("notes")))
    bridge.selectProject(NAME)
    assert "Test manifest." in changes[-1]
    bridge.setLanguage("es")
    assert len(changes) > 1 and changes[-1].endswith(bridge.selectedNotes())
    qml = (Path(__file__).resolve().parent.parent / "src" / "urtc_updater" / "qml" / "Main.qml").read_text(encoding="utf-8")
    assert "backend.notes" in qml and "backend.selectedNotes()" not in qml


def test_the_firmware_offer_comes_when_the_window_is_free_again(window, monkeypatch):
    qt_gui, bridge, application = window
    asked: list[bool] = []
    model = bridge.doctor
    monkeypatch.setattr(model, "offer_after_update", lambda project: asked.append(bridge.busy) or True)

    bridge._start_operation(False)
    bridge._on_action_result("URTC", [install.InstallResult(True, "done")])
    _settle(application, bridge)
    assert asked == [False]

    bridge._batch_updated = ["URTC"]   # a batch in which URTC was one of the updated ones
    bridge._on_action_result("2 projects", [install.InstallResult(True, "done"), install.InstallResult(False, "no")])
    _settle(application, bridge)
    assert asked == [False, False]


def test_a_batch_keeps_its_folder_and_does_the_shared_contracts_first(window, monkeypatch, tmp_path):
    qt_gui, bridge, application = window
    workspace = bridge.workspaceRoot
    used: list[tuple[str, str]] = []
    release = threading.Event()

    def pretend(entry_, root, **_options):
        release.wait(10)
        used.append((entry_.name, str(root)))
        return [install.InstallResult(True, "done")]

    monkeypatch.setattr(qt_gui, "install_or_update", pretend)
    monkeypatch.setattr(qt_gui, "_state_key", lambda *a, **k: "state_outdated")
    bridge.performBatch("update", True)
    assert bridge.canCancel
    bridge.setWorkspaceUrl(str(tmp_path))   # refused while the batch runs
    release.set()
    _settle(application, bridge)
    assert [name for name, _ in used] == ["URTC-COMMON", NAME] and {root for _, root in used} == {workspace}
    assert bridge.workspaceRoot == workspace


def test_the_window_does_not_say_saved_when_it_was_not(window, monkeypatch, tmp_path):
    _, bridge, _ = window
    monkeypatch.setattr(settings, "SETTINGS_PATH", tmp_path / "no such folder" / "settings.json")

    bridge.saveSecurity(True, True)

    assert bridge.text("settings_not_saved").split(":")[0] in bridge.activity[-1]


def test_only_the_pending_release_itself_clears_its_first_start_mark(window, monkeypatch, tmp_path):
    qt_gui, _, _ = window
    from urtc_updater import __version__

    mark = tmp_path / "first_start_pending.txt"
    mark.write_text("9.9.9", encoding="utf-8")
    assert not qt_gui._runs_the_pending_release(tmp_path)
    mark.write_text(__version__, encoding="utf-8")
    assert not qt_gui._runs_the_pending_release(tmp_path)   # this copy runs from the source folder, not from the releases folder
    monkeypatch.setattr(qt_gui, "__file__", str(tmp_path / "releases" / __version__ / "qt_gui.py"))
    assert qt_gui._runs_the_pending_release(tmp_path)


# --- the fallback window (no display: its methods are run on a bare object) -------------------------------------------

class _Record:
    """Stands for any widget or variable: remembers what it was told."""

    def __init__(self):
        self.values: list = []

    def set(self, value):
        self.values.append(value)

    def get(self):
        return self.values[-1] if self.values else ""

    def after(self, *_args):
        return None


def _fallback_window():
    gui = pytest.importorskip("urtc_updater.gui")
    window = object.__new__(gui.UpdaterGUI)
    window.lang = "en"
    window._work_queue = gui.queue.Queue()
    window.root = _Record()
    window.status_var = _Record()
    window.logged = []
    window._append_log = window.logged.append
    window._refresh_deploy_filter = window._update_summary = window._render_rows = lambda: None
    window._set_busy = lambda busy, status: window.status_var.set(status)
    return gui, window


def test_the_fallback_window_asks_before_the_build_check_from_its_own_thread():
    _, window = _fallback_window()
    window._put_build_question = lambda request: True
    answers: list = []
    worker = threading.Thread(target=lambda: answers.append(window._ask_build(object())))
    worker.start()
    end = time.monotonic() + 20
    while worker.is_alive() and time.monotonic() < end:
        window._poll_queue()
        time.sleep(0.02)
    worker.join(1)
    assert answers == [True]


def test_the_fallback_window_keeps_the_github_error_and_knows_about_new_commits(tmp_path: Path):
    gui, window = _fallback_window()
    window._work_queue.put(("remotes", ([], {}, ("GitHub is not there",), {})))

    window._poll_queue()

    assert "GitHub is not there" in window.status_var.get() and any("GitHub is not there" in line for line in window.logged)
    remote = make_remote(tmp_path)
    (local,) = discover_workspace(remote.workspace).projects
    answer = _github("1.0.0")([local.entry])[NAME]
    assert gui._state_key(local, answer, commits.NEW_COMMITS) == "state_new_commits"
    assert gui._state_key(local, answer, commits.UNKNOWN) == "state_commits_unchecked"
