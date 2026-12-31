# =============================================================================
# URTC-UPDATER - tests/test_update_keeps_local_work.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""What an update must never lose or refuse for the wrong reason: local work in the checkout, a signed release, a build check that says it was skipped,
a swap cut in the middle and a program that is running or writing while it is updated."""
from __future__ import annotations

import os
import subprocess
from pathlib import Path

import pytest
from repo_helpers import NAME, entry, git, make_remote

from urtc_updater import install, preserve


def _new_release(remote, version="1.1.0"):
    return remote.push(version, f"release {version}")


def _update(remote, **options):
    return install.clone_or_pull(entry(), remote.workspace, **options)


def test_dist_and_the_settings_of_the_checkout_survive_an_update(tmp_path: Path):
    remote = make_remote(tmp_path)
    (remote.checkout / "dist" / "release-1.0.0").mkdir(parents=True)
    (remote.checkout / "dist" / "release-1.0.0" / "package.bin").write_bytes(b"signed")
    git("config", "core.hooksPath", "my-hooks", cwd=remote.checkout)
    _new_release(remote)

    result = _update(remote)

    assert result.ok, result.message
    assert (remote.checkout / "dist" / "release-1.0.0" / "package.bin").read_bytes() == b"signed"
    assert git("config", "core.hooksPath", cwd=remote.checkout) == "my-hooks"


def test_an_update_is_refused_while_there_is_a_stash(tmp_path: Path):
    remote = make_remote(tmp_path)
    git("config", "user.email", "contract@example.invalid", cwd=remote.checkout)
    git("config", "user.name", "Contract", cwd=remote.checkout)
    (remote.checkout / "urtc.project.json").write_text("edited", encoding="utf-8")
    git("stash", cwd=remote.checkout)
    head = git("rev-parse", "HEAD", cwd=remote.checkout)
    _new_release(remote)

    result = _update(remote)

    assert not result.ok and result.message.code == "unsaved_git", result.message
    assert git("rev-parse", "HEAD", cwd=remote.checkout) == head and git("stash", "list", cwd=remote.checkout)


def test_a_signed_release_tag_is_enough_when_the_merge_commit_is_signed_by_someone_else(tmp_path: Path, monkeypatch):
    remote = make_remote(tmp_path)
    key = tmp_path / "signing_key"
    subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(key)], check=True)
    allowed = tmp_path / "allowed_signers"
    allowed.write_text("contract@example.invalid " + (tmp_path / "signing_key.pub").read_text(), encoding="utf-8")
    tip = _new_release(remote)
    for name, value in (("gpg.format", "ssh"), ("user.signingkey", str(key))):
        git("config", name, value, cwd=remote.seed)
    git("tag", "-s", "v1.1.0", "-m", "release", cwd=remote.seed)
    git("push", "origin", "v1.1.0", cwd=remote.seed)
    monkeypatch.setenv("URTC_UPDATER_REQUIRE_SIGNED", "1")
    monkeypatch.setenv("URTC_UPDATER_ALLOWED_SIGNERS", str(allowed))

    result = _update(remote)

    assert result.ok, result.message
    assert git("rev-parse", "HEAD", cwd=remote.checkout) == tip


def test_a_build_check_that_says_it_was_skipped_is_unavailable_not_failed(tmp_path: Path):
    (tmp_path / "build-test.bat").write_text("@echo off\r\necho BUILD_TEST=SKIPPED local builds are off\r\nexit /b 1\r\n", encoding="utf-8")
    (tmp_path / "build-test.sh").write_text("#!/bin/sh\necho BUILD_TEST=SKIPPED local builds are off\nexit 2\n", encoding="utf-8")

    result = install._run_build_script_at(tmp_path)

    assert not result.ok and result.unavailable


def test_a_swap_cut_between_the_two_renames_is_undone_at_the_next_start(tmp_path: Path):
    remote = make_remote(tmp_path)
    set_aside = remote.workspace / f"{NAME}.backup-00000001"
    preserve.begin_swap(remote.workspace, remote.checkout, set_aside, remote.workspace / "incoming")
    remote.checkout.rename(set_aside)

    install.recover_at_start(remote.workspace)

    assert (remote.checkout / "urtc.project.json").is_file() and not set_aside.exists()


def test_cleaning_copies_keeps_the_only_one_of_a_project_that_has_no_folder(tmp_path: Path):
    kept = tmp_path / f"{NAME}.backup-00000001"
    kept.mkdir()
    (kept / "data.txt").write_text("mine", encoding="utf-8")

    install.clean_workspace(tmp_path, keep=0)

    assert (kept / "data.txt").is_file()


def test_a_running_program_is_not_updated(tmp_path: Path, monkeypatch):
    remote = make_remote(tmp_path)
    head = git("rev-parse", "HEAD", cwd=remote.checkout)
    _new_release(remote)
    monkeypatch.setattr(preserve, "running_from", lambda path: ["python.exe"])

    result = _update(remote)

    assert not result.ok and result.message.code == "project_running", result.message
    assert git("rev-parse", "HEAD", cwd=remote.checkout) == head


def test_what_a_program_writes_while_the_new_copy_is_checked_is_carried_too(tmp_path: Path, monkeypatch):
    remote = make_remote(tmp_path)
    settings = remote.checkout / "local-settings.txt"
    settings.write_text("before", encoding="utf-8")
    _new_release(remote)
    build = install._run_build_script_at

    def build_while_the_program_writes(path, **options):
        settings.write_text("written during the check", encoding="utf-8")
        os.utime(settings, (settings.stat().st_atime, settings.stat().st_mtime + 5))
        return build(path, **options)

    monkeypatch.setattr(install, "_run_build_script_at", build_while_the_program_writes)

    result = _update(remote)

    assert result.ok, result.message
    assert settings.read_text(encoding="utf-8") == "written during the check"


if __name__ == "__main__":
    pytest.main([__file__])
