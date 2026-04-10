from pathlib import Path

from src.md_to_doc.scanner import scan_inputs
from src.md_to_doc.models import ConversionTask


def test_scan_inputs_returns_single_markdown_file(tmp_path: Path):
    md_file = tmp_path / "demo.md"
    md_file.write_text("# demo", encoding="utf-8")

    tasks = scan_inputs(md_file, recursive=False)

    assert len(tasks) == 1
    assert tasks[0].source_path == md_file
    assert tasks[0].relative_path == Path("demo.md")
    assert tuple(ConversionTask.__dataclass_fields__) == (
        "source_path",
        "temp_dir",
        "relative_path",
    )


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
    assert tasks[0].relative_path == Path("nested") / "demo.md"
    assert tasks[0].temp_dir == custom_temp_dir / "nested" / "demo"


def test_scan_inputs_recursive_skips_tmp_intermediate_markdown(tmp_path: Path):
    source_root = tmp_path / "docs"
    source_root.mkdir()

    real_file = source_root / "nested" / "demo.md"
    real_file.parent.mkdir(parents=True)
    real_file.write_text("# demo", encoding="utf-8")

    intermediate_file = source_root / "nested" / ".tmp" / "demo.preprocessed.md"
    intermediate_file.parent.mkdir(parents=True)
    intermediate_file.write_text("# preprocessed", encoding="utf-8")

    tasks = scan_inputs(source_root, recursive=True)

    assert [task.source_path for task in tasks] == [real_file]
