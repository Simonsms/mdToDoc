from pathlib import Path

from src.md_to_doc.preprocessor import (
    build_mermaid_command,
    replace_mermaid_blocks,
    strip_generated_symbols,
)


def test_replace_mermaid_blocks_rewrites_code_fence_to_image_reference(
    tmp_path: Path,
):
    markdown = """```mermaid
flowchart LR
  A --> B
```"""

    rendered = replace_mermaid_blocks(markdown, tmp_path)

    assert "![mermaid-" in rendered


def test_strip_generated_symbols_removes_decorative_characters():
    cleaned = strip_generated_symbols("状态 🔴 高危")

    assert "🔴" not in cleaned


def test_build_mermaid_command_contains_input_and_output_paths(tmp_path: Path):
    command = build_mermaid_command(
        mmdc_path=tmp_path / "mmdc.cmd",
        input_path=tmp_path / "demo.mmd",
        output_path=tmp_path / "demo.png",
    )

    assert command[0].endswith("mmdc.cmd")
    assert "-i" in command
    assert "-o" in command
