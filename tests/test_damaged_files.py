# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
"""Damaged files on disk: evidence log, settings and project manifest are answered, never with an unhandled error."""
import json

import pytest

from urtc_updater import evidence, project_manifest, settings

DEEP = "[" * 200_000
LONG = '{"a": ' + "9" * 5000 + "}"


@pytest.mark.parametrize("damaged", ["[]", "5", '"a"', DEEP, LONG, '{"hash": "\\ud800"}'], ids=["list", "number", "text", "deep", "long-number", "surrogate"])
def test_a_damaged_line_of_the_evidence_is_named_and_the_log_keeps_working(tmp_path, damaged):
    path = tmp_path / evidence.EVIDENCE_DIRECTORY / evidence.EVIDENCE_FILE
    path.parent.mkdir(parents=True)
    path.write_text(damaged + "\n", encoding="utf-8")
    assert evidence.record_attempt(tmp_path, project="p", before={}, after={}, ok=True, message="m") == path
    assert [line["project"] for line in evidence.read_attempts(tmp_path)] == ["p"]
    assert any(problem.startswith("line 1:") for problem in evidence.verify_chain(tmp_path))
    exported = json.loads(evidence.export_evidence(tmp_path, tmp_path / "out.json").read_text(encoding="utf-8"))
    assert exported["chainIntact"] is False and len(exported["entries"]) == 1


def test_a_damaged_byte_in_the_evidence_does_not_stop_the_next_record(tmp_path):
    path = tmp_path / evidence.EVIDENCE_DIRECTORY / evidence.EVIDENCE_FILE
    path.parent.mkdir(parents=True)
    path.write_bytes(b"\xff\n")
    assert evidence.record_attempt(tmp_path, project="p", before={}, after={}, ok=True, message="m") == path
    assert len(evidence.read_attempts(tmp_path)) == 1
    assert evidence.verify_chain(tmp_path)


@pytest.mark.parametrize("text", [DEEP, LONG], ids=["deep", "long-number"])
def test_a_damaged_settings_file_is_corrupt_and_left_alone(tmp_path, monkeypatch, text):
    path = tmp_path / "settings.json"
    path.write_text(text, encoding="utf-8")
    monkeypatch.setattr(settings, "SETTINGS_PATH", path)
    assert settings.load_settings() == {}
    assert settings.settings_state() == "corrupt"
    settings.save_settings(lang="spanish")
    assert path.read_text(encoding="utf-8") == text


@pytest.mark.parametrize("text", [DEEP, LONG], ids=["deep", "long-number"])
def test_a_damaged_manifest_is_refused_as_a_manifest(text):
    with pytest.raises(project_manifest.ManifestValidationError):
        project_manifest.parse_manifest(text)


def test_a_version_part_too_long_to_be_a_number_is_not_a_version():
    assert project_manifest.VERSION_RE.fullmatch("9" * 5000 + ".0.0") is None
    assert project_manifest.VERSION_RE.fullmatch("0.8.0.1")
