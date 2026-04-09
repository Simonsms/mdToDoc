from pathlib import Path

from src.md_to_doc.preprocessor import replace_mermaid_blocks, strip_generated_symbols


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
