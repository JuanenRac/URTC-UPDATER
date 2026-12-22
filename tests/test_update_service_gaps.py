# =============================================================================
# URTC-UPDATER - tests/test_update_service_gaps.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""The steps of "Check for updates" that the other tests do not reach: the options and where they come from, the places where a release is kept,
a listing that is cut, too big or not JSON, a download that is cut, a package taken from a file that is wrong, and the first start of a new release."""
from __future__ import annotations

import http.client
from pathlib import Path

import pytest

from urtc_updater.urtc_pkg import self_update as su
from urtc_updater.urtc_pkg import update_service as svc


class Stream:
    def __init__(self, data: bytes = b"", error: Exception | None = None) -> None:
        self.data, self.error = data, error

    def __enter__(self) -> Stream:
        return self

    def __exit__(self, *_args) -> None:
        return None

    def read(self, size: int = -1) -> bytes:
        if self.error is not None:
            raise self.error
        return self.data[:size] if size >= 0 else self.data


def service(tmp_path: Path, fetch=None, **kwargs) -> svc.UpdateService:
    return svc.UpdateService("urtc-updater", "1.0.0", root=tmp_path, fetch=fetch or (lambda url: Stream()), platform="linux-x64", **kwargs)


@pytest.mark.parametrize("text, expected", [("1", True), (" TRUE ", True), ("yes", True), ("on", True), ("0", False), ("No", False), ("off", False), ("false", False),
                                            ("", None), ("maybe", None)])
def test_an_environment_flag_is_a_boolean_or_nothing(text, expected):
    assert svc._env_flag({"X": text}, "X") is expected
    assert svc._env_flag({}, "X") is None


def test_the_environment_wins_over_the_settings_and_a_value_that_is_not_a_boolean_is_ignored():
    settings = {"update_auto_check": True, "update_require_confirmation": "no"}
    assert svc.policy_from(settings, {}) == svc.UpdatePolicy(auto_check=True, require_confirmation=True)
    env = {svc.ENV_AUTO_CHECK: "0", svc.ENV_REQUIRE_CONFIRMATION: "0"}
    assert svc.policy_from(settings, env) == svc.UpdatePolicy(auto_check=False, require_confirmation=False)
    assert svc.policy_from(None, {}) == svc.UpdatePolicy()


def test_the_policy_reads_the_real_environment_when_none_is_given(monkeypatch):
    monkeypatch.setenv(svc.ENV_AUTO_CHECK, "1")
    assert svc.policy_from().auto_check is True


def test_a_run_that_lowers_a_protection_is_named():
    saved = svc.UpdatePolicy()
    assert svc.lowering_warnings(saved, svc.UpdatePolicy(auto_check=True, require_confirmation=False)) == ["confirmation_off", "auto_check_on"]
    assert svc.lowering_warnings(saved, saved) == []
    assert svc.is_lowering(saved, svc.UpdatePolicy(auto_check=True)) is True
    assert svc.is_lowering(svc.UpdatePolicy(auto_check=True, require_confirmation=False), saved) is False


def test_the_folder_of_the_releases_depends_on_the_system(monkeypatch):
    home = Path("/home/person")
    monkeypatch.setattr(Path, "home", staticmethod(lambda: home))
    assert svc.default_root("app", {svc.ENV_ROOT: " /custom "}, "linux") == Path("/custom") / "app"
    assert svc.default_root("app", {"LOCALAPPDATA": "/local"}, "Windows") == Path("/local") / "URTC" / "app"
    assert svc.default_root("app", {}, "windows") == home / "AppData" / "Local" / "URTC" / "app"
    assert svc.default_root("app", {}, "Darwin") == home / "Library" / "Application Support" / "URTC" / "app"
    assert svc.default_root("app", {"XDG_DATA_HOME": "/xdg"}, "linux") == Path("/xdg") / "URTC" / "app"
    assert svc.default_root("app", {}, "linux") == home / ".local" / "share" / "URTC" / "app"


def test_the_system_and_the_real_environment_are_used_when_none_is_given(monkeypatch, tmp_path):
    monkeypatch.setenv(svc.ENV_ROOT, str(tmp_path))
    assert svc.default_root("app") == tmp_path / "app"


def test_a_redirect_to_a_host_that_is_not_allowed_is_refused_before_it_is_followed():
    handler = svc._CheckedRedirects()
    with pytest.raises(su.UpdateError) as caught:
        handler.redirect_request(None, None, 302, "Found", {}, "http://example.com/file")
    assert caught.value.code == "bad_host"


def test_the_default_fetch_refuses_an_address_that_is_not_https_on_an_allowed_host():
    with pytest.raises(su.UpdateError) as caught:
        svc.urllib_fetch("http://api.github.com/repos/x/y/releases/latest")
    assert caught.value.code == "bad_host"


def test_the_repository_and_the_address_of_the_listing_follow_the_name_of_the_program(tmp_path):
    one = service(tmp_path)
    assert one.release_url() == f"https://api.github.com/repos/{svc.GITHUB_OWNER}/URTC-UPDATER/releases/latest"


def test_a_listing_that_is_cut_short_is_a_network_error(tmp_path):
    one = service(tmp_path, fetch=lambda url: Stream(error=http.client.IncompleteRead(b"x")))
    with pytest.raises(OSError, match="cut short"):
        one.check()


def test_a_listing_bigger_than_two_megabytes_is_refused(tmp_path):
    one = service(tmp_path, fetch=lambda url: Stream(b"x" * (2 * 1024 * 1024 + 5)))
    with pytest.raises(su.UpdateError) as caught:
        one.check()
    assert caught.value.code == "too_big"


def test_a_listing_that_is_not_json_is_refused(tmp_path):
    one = service(tmp_path, fetch=lambda url: Stream(b"<html>"))
    with pytest.raises(su.UpdateError) as caught:
        one.check()
    assert caught.value.code == "bad_release_listing"


def test_a_check_with_nothing_newer_says_so_and_notes_it_in_the_history(tmp_path, monkeypatch):
    monkeypatch.setattr(su, "find_update", lambda release, app, installed, platform: None)
    one = service(tmp_path, fetch=lambda url: Stream(b"{}"))
    assert one.check() is None
    assert any(entry.get("result") == "none" for entry in one.history())


def test_a_history_that_cannot_be_written_does_not_stop_a_check(tmp_path, monkeypatch):
    def refuse(*_args, **_kwargs):
        raise OSError("read-only")

    monkeypatch.setattr(su, "find_update", lambda release, app, installed, platform: None)
    monkeypatch.setattr(su, "_history", refuse)
    assert service(tmp_path, fetch=lambda url: Stream(b"{}")).check() is None


def fake_offer() -> su.Offer:
    asset = su.Asset("urtc-updater-1.1.0-linux-x64.zip", "https://github.com/x", 1)
    return su.Offer("urtc-updater", "1.1.0", "linux-x64", "v1.1.0", "", "", asset, asset, asset, "")


def test_a_download_that_is_cut_short_is_a_network_error(tmp_path, monkeypatch):
    def cut(*_args, **_kwargs):
        raise http.client.IncompleteRead(b"x")

    monkeypatch.setattr(su, "download_package", cut)
    with pytest.raises(OSError, match="download was cut short"):
        service(tmp_path).prepare(fake_offer())


def test_a_package_that_fails_the_check_is_deleted_and_the_refusal_is_noted(tmp_path, monkeypatch):
    package = tmp_path / "downloads" / "p.zip"
    package.parent.mkdir()
    package.write_bytes(b"data")
    monkeypatch.setattr(su, "download_package", lambda *_a, **_k: (package, "00", b"sig"))

    def refuse(*_args, **_kwargs):
        raise su.UpdateError("bad_signature", "no")

    monkeypatch.setattr(su, "verify_package", refuse)
    one = service(tmp_path)
    with pytest.raises(su.UpdateError):
        one.prepare(fake_offer())
    assert not package.exists()
    assert any(entry.get("result") == "refused" for entry in one.history())


def test_a_package_that_passes_is_kept_and_prepared(tmp_path, monkeypatch):
    package = tmp_path / "downloads" / "p.zip"
    package.parent.mkdir()
    package.write_bytes(b"data")
    monkeypatch.setattr(su, "download_package", lambda *_a, **_k: (package, "ab", b"sig"))
    monkeypatch.setattr(su, "verify_package", lambda *_a, **_k: None)
    prepared = service(tmp_path).prepare(fake_offer())
    assert prepared.path == package and prepared.sha256 == "ab" and package.exists()


@pytest.mark.parametrize("name, code", [
    ("not-a-package.txt", "bad_package_name"),
    ("other-app-1.1.0-linux-x64.zip", "app_info_mismatch"),
    ("urtc-updater-1.1.0-windows-x64.zip", "unsupported_platform"),
    ("urtc-updater-1.0.0-linux-x64.zip", "not_newer"),
    ("urtc-updater-0.9.0-linux-x64.tar.gz", "not_newer"),
])
def test_a_package_from_a_file_is_refused_for_its_name_before_anything_is_read(tmp_path, name, code):
    with pytest.raises(su.UpdateError) as caught:
        service(tmp_path).prepare_local(tmp_path / name)
    assert caught.value.code == code


def test_a_package_from_a_file_needs_its_checksum_and_signature_next_to_it(tmp_path):
    package = tmp_path / "urtc-updater-1.1.0-linux-x64.zip"
    package.write_bytes(b"data")
    with pytest.raises(su.UpdateError) as caught:
        service(tmp_path).prepare_local(package)
    assert caught.value.code == "incomplete_release"
    (tmp_path / (package.name + ".sha256")).write_text("", encoding="ascii")
    (tmp_path / (package.name + ".sig")).write_text("zz", encoding="ascii")
    with pytest.raises(su.UpdateError) as again:
        service(tmp_path).prepare_local(package)
    assert again.value.code == "incomplete_release"


def test_a_package_from_a_file_that_passes_is_prepared_and_noted_as_from_a_file(tmp_path, monkeypatch):
    package = tmp_path / "urtc-updater-1.1.0-linux-x64.zip"
    package.write_bytes(b"data")
    (tmp_path / (package.name + ".sha256")).write_text("ABCD  file\n", encoding="ascii")
    (tmp_path / (package.name + ".sig")).write_text("0a0b\n", encoding="ascii")
    monkeypatch.setattr(su, "verify_package", lambda *_a, **_k: None)
    one = service(tmp_path)
    prepared = one.prepare_local(package)
    assert prepared.sha256 == "abcd" and prepared.offer.version == "1.1.0"
    assert one.history()[-1]["source"] == "file"


def test_nothing_is_installed_until_the_person_confirms(tmp_path):
    one = service(tmp_path)
    prepared = svc.Prepared(fake_offer(), tmp_path / "p.zip", "ab")
    with pytest.raises(su.UpdateError) as caught:
        one.install(prepared)
    assert caught.value.code == "confirmation_required"


def test_an_installed_download_is_removed_and_the_first_start_is_pending(tmp_path, monkeypatch):
    downloads = tmp_path / "downloads"
    downloads.mkdir()
    package = downloads / "p.zip"
    package.write_bytes(b"data")
    seen: list = []
    monkeypatch.setattr(su, "install_package", lambda archive, root, offer, reason, sha: seen.append(reason) or tmp_path / "releases" / "1.1.0")
    one = service(tmp_path, busy=lambda: "a flash is running")
    final = one.install(svc.Prepared(fake_offer(), package, "ab"), confirmed=True)
    assert final == tmp_path / "releases" / "1.1.0" and seen == ["a flash is running"]
    assert not package.exists()
    assert svc.pending_first_start(tmp_path) == "1.1.0"


def test_a_package_picked_by_hand_from_another_folder_stays_where_it_is(tmp_path, monkeypatch):
    package = tmp_path / "elsewhere.zip"
    package.write_bytes(b"data")
    monkeypatch.setattr(su, "install_package", lambda *_a, **_k: tmp_path / "releases" / "1.1.0")
    service(tmp_path, policy=svc.UpdatePolicy(require_confirmation=False)).install(svc.Prepared(fake_offer(), package, "ab"))
    assert package.exists()


def test_the_steps_of_the_history_and_the_rollback_are_the_ones_of_the_core(tmp_path, monkeypatch):
    monkeypatch.setattr(su, "rollback", lambda root: "1.0.0")
    monkeypatch.setattr(su, "current_version", lambda root: "1.1.0")
    one = service(tmp_path)
    assert one.rollback() == "1.0.0" and one.current() == "1.1.0"


def test_the_first_start_is_cleared_once_and_a_second_call_finds_nothing(tmp_path, monkeypatch):
    finished: list = []
    monkeypatch.setattr(su, "finish_first_start", lambda root, ok: finished.append(ok))
    assert svc.mark_started(tmp_path) is False
    (tmp_path / svc.PENDING_FILE).write_text("1.1.0\n", encoding="utf-8")
    assert svc.pending_first_start(tmp_path) == "1.1.0"
    assert svc.mark_started(tmp_path) is True and finished == [True]
    assert svc.mark_started(tmp_path) is False


def test_a_pending_file_that_is_empty_or_missing_is_no_pending_start(tmp_path):
    assert svc.pending_first_start(tmp_path) is None
    (tmp_path / svc.PENDING_FILE).write_text("  \n", encoding="utf-8")
    assert svc.pending_first_start(tmp_path) is None


def test_a_pending_file_that_cannot_be_removed_leaves_the_start_pending(tmp_path, monkeypatch):
    (tmp_path / svc.PENDING_FILE).write_text("1.1.0\n", encoding="utf-8")

    def refuse(self, *_args, **_kwargs):
        raise OSError("locked")

    monkeypatch.setattr(Path, "unlink", refuse)
    assert svc.mark_started(tmp_path) is False

