from pathlib import Path
import hashlib

from src.md_to_doc.preprocessor import (
    apply_heading_numbering,
    build_mermaid_command,
    clean_special_symbols,
    extract_document_topic,
    render_mermaid_diagram,
    replace_mermaid_blocks,
    strip_horizontal_rules,
    strip_manual_toc,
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


def test_extract_document_topic_prefers_first_h1():
    markdown = """# 表单引擎性能问题诊断与整改方案

## 一、问题概览
"""

    topic = extract_document_topic(markdown, fallback_name="demo")

    assert topic == "表单引擎性能问题诊断与整改方案"


def test_extract_document_topic_falls_back_to_file_name_when_h1_missing():
    markdown = """## 一、问题概览

正文
"""

    topic = extract_document_topic(markdown, fallback_name="表单引擎性能问题诊断与整改方案")

    assert topic == "表单引擎性能问题诊断与整改方案"


def test_build_mermaid_command_contains_input_and_output_paths(tmp_path: Path):
    command = build_mermaid_command(
        mmdc_path=tmp_path / "mmdc.cmd",
        input_path=tmp_path / "demo.mmd",
        output_path=tmp_path / "demo.png",
    )

    assert command[0].endswith("mmdc.cmd")
    assert "-i" in command
    assert "-o" in command


def test_strip_manual_toc_removes_heading_and_list_block():
    markdown = """# 标题

## 目录

- [一](#一)
- [二](#二)

## 一

正文
"""

    cleaned = strip_manual_toc(markdown)

    assert "## 目录" not in cleaned
    assert "- [一](#一)" not in cleaned
    assert "## 一" in cleaned


def test_strip_horizontal_rules_removes_markdown_thematic_breaks():
    markdown = """# 标题

---

## 一

正文
"""

    cleaned = strip_horizontal_rules(markdown)

    assert "---" not in cleaned
    assert "## 一" in cleaned


def test_strip_horizontal_rules_preserves_yaml_front_matter():
    markdown = """---
title: 示例文档
author: 测试
---

# 标题

---

正文
"""

    cleaned = strip_horizontal_rules(markdown)
    lines = cleaned.splitlines()

    assert lines[:4] == ["---", "title: 示例文档", "author: 测试", "---"]
    assert "---" not in lines[4:]


def test_clean_special_symbols_removes_checkmarks_but_keeps_code_fences():
    markdown = """影响的业务场景: - ✓ 台账列表查询 - ✔ 业务数据查询

```java
// 保留 ✓
String text = "✅";
```
"""

    cleaned = clean_special_symbols(markdown, allow_special_symbols=False)

    prose_block = cleaned.split("```", maxsplit=1)[0]

    assert "✓" not in prose_block
    assert "✔" not in prose_block
    assert "// 保留 ✓" in cleaned
    assert 'String text = "✅";' in cleaned


def test_clean_special_symbols_uses_configured_symbol_list():
    markdown = "业务标记 @ 保留说明"

    cleaned = clean_special_symbols(
        markdown,
        allow_special_symbols=False,
        configured_symbols=["@"],
    )

    assert "@" not in cleaned


def test_apply_heading_numbering_fills_missing_h3_and_h4_numbers_only():
    markdown = """## 二、P0 致命问题（本周必须修复）

### 问题 #1: 严重数据冗余 - 双重存储

#### 问题描述

### 2.2 已有编号标题
"""

    numbered = apply_heading_numbering(markdown, mode="fill_missing")

    assert "### 2.1 问题 #1: 严重数据冗余 - 双重存储" in numbered
    assert "#### 2.1.1 问题描述" in numbered
    assert "### 2.2 已有编号标题" in numbered


def test_apply_heading_numbering_continues_after_existing_h3_number():
    markdown = """## 二、P0 致命问题（本周必须修复）

### 2.2 已有编号标题

#### 问题描述
"""

    numbered = apply_heading_numbering(markdown, mode="fill_missing")

    assert "### 2.2 已有编号标题" in numbered
    assert "#### 2.2.1 问题描述" in numbered


def test_render_mermaid_diagram_uses_stable_md5_name(
    tmp_path: Path,
    monkeypatch,
):
    diagram_text = "flowchart LR\n  A --> B"
    expected_name = (
        f"mermaid-{hashlib.md5(diagram_text.encode('utf-8')).hexdigest()[:12]}.png"
    )

    monkeypatch.setattr(
        "src.md_to_doc.preprocessor.resolve_tool_path",
        lambda _tool_name, _candidates: tmp_path / "mmdc.cmd",
    )

    def fake_run(*args, **kwargs):
        return None

    monkeypatch.setattr("src.md_to_doc.preprocessor.subprocess.run", fake_run)

    output_path, assets = render_mermaid_diagram(diagram_text, tmp_path)

    assert output_path.name == expected_name
    assert assets == [tmp_path / expected_name.replace(".png", ".mmd"), tmp_path / expected_name]


def test_replace_mermaid_blocks_with_assets_returns_generated_files(
    tmp_path: Path,
    monkeypatch,
):
    from src.md_to_doc.preprocessor import replace_mermaid_blocks_with_assets

    markdown = """```mermaid
flowchart LR
  A --> B
```"""
    png_path = tmp_path / "mermaid" / "demo.png"
    mmd_path = tmp_path / "mermaid" / "demo.mmd"

    monkeypatch.setattr(
        "src.md_to_doc.preprocessor.render_mermaid_diagram",
        lambda _diagram_text, _asset_dir: (png_path, [mmd_path, png_path]),
    )

    rendered, assets = replace_mermaid_blocks_with_assets(markdown, tmp_path / "mermaid")

    assert "![mermaid-diagram]" in rendered
    assert assets == [mmd_path, png_path]
