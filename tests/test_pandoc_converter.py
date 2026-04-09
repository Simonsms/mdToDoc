from pathlib import Path

from src.md_to_doc.pandoc_converter import build_pandoc_command


def test_build_pandoc_command_contains_reference_doc_and_filter(tmp_path: Path):
    command = build_pandoc_command(
        pandoc_path=tmp_path / "pandoc.exe",
        source_path=tmp_path / "demo.md",
        output_path=tmp_path / "demo.docx",
        template_path=tmp_path / "template.docx",
        filter_path=tmp_path / "filter.lua",
    )

    assert command[0].endswith("pandoc.exe")
    assert "--reference-doc" in command
    assert "--lua-filter" in command
