from pathlib import Path

import src.md_to_doc.runtime as runtime_module
from src.md_to_doc.runtime import (
    application_root,
    bundled_cli_executable_path,
    resource_root,
    user_data_dir,
)


def test_application_root_uses_repo_root_when_not_frozen(monkeypatch):
    monkeypatch.setattr(runtime_module.sys, "frozen", False, raising=False)

    assert application_root() == Path(__file__).resolve().parent.parent


def test_application_root_uses_executable_parent_when_frozen(monkeypatch, tmp_path):
    executable = tmp_path / "dist" / "mdToDoc.exe"
    executable.parent.mkdir(parents=True)
    executable.write_text("", encoding="utf-8")
    monkeypatch.setattr(runtime_module.sys, "frozen", True, raising=False)
    monkeypatch.setattr(runtime_module.sys, "executable", str(executable), raising=False)

    assert application_root() == executable.parent


def test_resource_root_uses_meipass_when_frozen(monkeypatch, tmp_path):
    executable = tmp_path / "dist" / "mdToDoc.exe"
    executable.parent.mkdir(parents=True)
    executable.write_text("", encoding="utf-8")
    bundle_root = executable.parent / "_internal"
    bundle_root.mkdir()
    monkeypatch.setattr(runtime_module.sys, "frozen", True, raising=False)
    monkeypatch.setattr(runtime_module.sys, "executable", str(executable), raising=False)
    monkeypatch.setattr(runtime_module.sys, "_MEIPASS", str(bundle_root), raising=False)

    assert resource_root() == bundle_root


def test_user_data_dir_prefers_appdata(monkeypatch, tmp_path):
    monkeypatch.setenv("APPDATA", str(tmp_path))

    assert user_data_dir() == tmp_path / "mdToDoc"


def test_bundled_cli_executable_path_points_to_dist_folder(tmp_path):
    assert bundled_cli_executable_path(tmp_path) == tmp_path / "mdToDoc-cli.exe"
