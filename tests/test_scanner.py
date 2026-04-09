from pathlib import Path

from src.md_to_doc.scanner import scan_inputs


def test_scan_inputs_returns_single_markdown_file(tmp_path: Path):
    md_file = tmp_path / "demo.md"
    md_file.write_text("# demo", encoding="utf-8")

    tasks = scan_inputs(md_file, recursive=False)

    assert len(tasks) == 1
    assert tasks[0].source_path == md_file
    assert hasattr(tasks[0], "output_path") is False


def test_scan_inputs_uses_custom_temp_dir_for_single_file(tmp_path: Path):
    md_file = tmp_path / "demo.md"
    md_file.write_text("# demo", encoding="utf-8")
    custom_temp_dir = tmp_path / "temp-root"

    tasks = scan_inputs(md_file, recursive=False, temp_root=custom_temp_dir)

    assert len(tasks) == 1
    assert tasks[0].temp_dir == custom_temp_dir / "demo"


def test_scan_inputs_uses_relative_structure_under_custom_temp_dir(
    tmp_path: Path,
):
    source_root = tmp_path / "docs"
    nested_file = source_root / "nested" / "demo.md"
    nested_file.parent.mkdir(parents=True)
    nested_file.write_text("# demo", encoding="utf-8")
    custom_temp_dir = tmp_path / "temp-root"

    tasks = scan_inputs(source_root, recursive=True, temp_root=custom_temp_dir)

    assert len(tasks) == 1
    assert tasks[0].temp_dir == custom_temp_dir / "nested" / "demo"
