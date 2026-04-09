from pathlib import Path

from src.md_to_doc.scanner import scan_inputs


def test_scan_inputs_returns_single_markdown_file(tmp_path: Path):
    md_file = tmp_path / "demo.md"
    md_file.write_text("# demo", encoding="utf-8")

    tasks = scan_inputs(md_file, recursive=False)

    assert len(tasks) == 1
    assert tasks[0].source_path == md_file
