# =============================================================================
# URTC-UPDATER - tests/test_common_copy.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""The update modules and the dialog are copies of URTC-COMMON: nobody edits them by hand, and they do not fall behind the shared repository when it is next to this one."""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
COMMON = ROOT.parent / "URTC-COMMON"
LOCKS = (
    ROOT / "src" / "urtc_updater" / "urtc_pkg" / "urtc_common.lock.json",
    ROOT / "src" / "urtc_updater" / "qml" / "urtc_common.lock.json",
)


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def _shared_repository():
    """URTC-COMMON next to this one. On a CI runner its absence is a failure, not a skip: a check that never runs would pass with copies of any age."""
    if not COMMON.is_dir():
        message = "URTC-COMMON is not next to this repository"
        if os.environ.get("CI") or os.environ.get("URTC_CI") == "1":
            pytest.fail(message + ": the workflow must check it out before the tests")
        pytest.skip(message)


@pytest.mark.parametrize("lock_path", LOCKS, ids=lambda path: path.parent.name)
def test_a_copied_file_is_not_edited_by_hand(lock_path):
    lock = json.loads(lock_path.read_text(encoding="utf-8"))
    assert lock["files"], "the lock lists no file"
    for name, expected in lock["files"].items():
        assert _digest(lock_path.parent / name) == expected["sha256"], f"{name} differs from the lock: sync it again instead of editing it"


#: The folder names the updater gives to the copy it checks before accepting an update or a new installation.
_UPDATE_CHECK_FOLDER = re.compile(r"^\..+\.(?:update|clone)-[0-9a-f]{32}$")


def _in_update_check() -> bool:
    """True on a person's computer while the updater checks a candidate: the shared repository next to it is whatever version they have."""
    return os.environ.get("URTC_UPDATER_CANDIDATE") == "1" or _UPDATE_CHECK_FOLDER.match(ROOT.name) is not None


@pytest.mark.parametrize("lock_path", LOCKS, ids=lambda path: path.parent.name)
def test_the_copies_have_not_fallen_behind_the_shared_repository(lock_path):
    if _in_update_check():
        pytest.skip("comparing with the neighbouring shared repository is for development and CI, not for accepting an update")
    _shared_repository()
    lock = json.loads(lock_path.read_text(encoding="utf-8"))
    for name, entry in lock["files"].items():
        assert _digest(lock_path.parent / name) == _digest(COMMON / entry["from"]), f"{name} fell behind URTC-COMMON: run vendor_copy.py sync again"


def test_on_a_runner_a_missing_shared_repository_fails_instead_of_skipping(monkeypatch, tmp_path):
    monkeypatch.setattr(sys.modules[__name__], "COMMON", tmp_path / "nowhere")
    monkeypatch.setenv("CI", "true")
    with pytest.raises(pytest.fail.Exception):
        _shared_repository()
    monkeypatch.delenv("CI")
    monkeypatch.delenv("URTC_CI", raising=False)
    with pytest.raises(pytest.skip.Exception):
        _shared_repository()


@pytest.mark.parametrize("lock_path", LOCKS, ids=lambda path: path.parent.name)
def test_an_update_check_does_not_compare_with_a_shared_repository_of_another_version(monkeypatch, tmp_path, lock_path):
    (tmp_path / "spec").mkdir()
    monkeypatch.setattr(sys.modules[__name__], "COMMON", tmp_path)   # a neighbour that has none of the copied files
    monkeypatch.setenv("URTC_UPDATER_CANDIDATE", "1")
    with pytest.raises(pytest.skip.Exception):
        test_the_copies_have_not_fallen_behind_the_shared_repository(lock_path)


def test_every_workflow_job_that_runs_the_tests_checks_out_the_shared_repository_first():
    text = (ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8")
    jobs = re.split(r"(?m)^  (?=[a-z_-]+:$)", text.split("\njobs:\n", 1)[1])
    with_tests = [job for job in jobs if "-m pytest" in job]
    assert with_tests
    for job in with_tests:
        assert "URTC-COMMON.git ../URTC-COMMON" in job and job.index("URTC-COMMON.git") < job.index("-m pytest"), job.splitlines()[0]
