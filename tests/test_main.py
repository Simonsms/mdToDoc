from pathlib import Path

from main import _build_output_path, _ensure_output_directory


def test_build_output_path_returns_file_path_when_output_is_docx(tmp_path: Path):
    source_path = tmp_path / "demo.md"
    output_target = tmp_path / "result.docx"

    output_path = _build_output_path(source_path, output_target)

    assert output_path == output_target


def test_ensure_output_directory_uses_parent_for_docx_output(tmp_path: Path):
    output_target = tmp_path / "nested" / "result.docx"

    _ensure_output_directory(output_target)

    assert output_target.parent.exists()
    assert output_target.parent.is_dir()
    assert not output_target.exists()


def test_ensure_output_directory_creates_folder_for_directory_output(tmp_path: Path):
    output_target = tmp_path / "exports"

    _ensure_output_directory(output_target)

    assert output_target.exists()
    assert output_target.is_dir()
