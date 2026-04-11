from pathlib import Path

from main import (
    _build_output_path,
    _cleanup_intermediate_files,
    _ensure_output_directory,
    _resolve_config_path,
    _resolve_filter_path,
    _resolve_toc_title,
    _validate_output_target,
)
from src.md_to_doc.models import ConversionTask
from src.md_to_doc.environment import project_root


def test_build_output_path_returns_file_path_when_output_is_docx(tmp_path: Path):
    source_path = tmp_path / "demo.md"
    output_target = tmp_path / "result.docx"

    output_path = _build_output_path(source_path, output_target)

    assert output_path == output_target


def test_build_output_path_preserves_relative_directory_structure(tmp_path: Path):
    source_path = tmp_path / "docs" / "nested" / "demo.md"
    output_target = tmp_path / "exports"

    output_path = _build_output_path(
        source_path,
        output_target,
        Path("nested") / "demo.md",
    )

    assert output_path == output_target / "nested" / "demo.docx"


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


def test_validate_output_target_rejects_multiple_inputs_for_single_docx(
    tmp_path: Path,
):
    output_target = tmp_path / "result.docx"
    tasks = [
        ConversionTask(
            source_path=tmp_path / "a.md",
            temp_dir=tmp_path / ".tmp",
        ),
        ConversionTask(
            source_path=tmp_path / "b.md",
            temp_dir=tmp_path / ".tmp",
        ),
    ]

    try:
        _validate_output_target(tasks, output_target)
    except ValueError as error:
        assert "single .docx output path" in str(error)
    else:
        assert False, "expected ValueError for multiple inputs to one docx output"


def test_resolve_config_path_uses_project_mapping_when_missing():
    resolved = _resolve_config_path(None)

    assert resolved == project_root() / "config" / "mapping.yaml"


def test_resolve_config_path_preserves_explicit_relative_path():
    resolved = _resolve_config_path("custom/config.yaml")

    assert resolved == Path("custom/config.yaml")


def test_resolve_filter_path_uses_project_root():
    resolved = _resolve_filter_path()

    assert resolved == project_root() / "filters" / "md_to_docx.lua"


def test_resolve_toc_title_uses_document_topic_when_enabled(tmp_path: Path):
    markdown = "# 表单引擎性能问题诊断与整改方案\n\n## 一、问题概览\n"

    toc_title = _resolve_toc_title(
        markdown,
        tmp_path / "demo.md",
        {"document": {"toc_title_mode": "document_topic"}},
    )

    assert toc_title == "表单引擎性能问题诊断与整改方案"


def test_resolve_toc_title_falls_back_to_file_name_when_h1_missing(tmp_path: Path):
    markdown = "## 一、问题概览\n"

    toc_title = _resolve_toc_title(
        markdown,
        tmp_path / "表单引擎性能问题诊断与整改方案.md",
        {"document": {"toc_title_mode": "document_topic"}},
    )

    assert toc_title == "表单引擎性能问题诊断与整改方案"


def test_cleanup_intermediate_files_removes_generated_assets(tmp_path: Path):
    temp_markdown_path = tmp_path / "demo.preprocessed.md"
    temp_markdown_path.write_text("demo", encoding="utf-8")
    mmd_path = tmp_path / "mermaid" / "demo.mmd"
    png_path = tmp_path / "mermaid" / "demo.png"
    mmd_path.parent.mkdir(parents=True)
    mmd_path.write_text("graph TD", encoding="utf-8")
    png_path.write_text("png", encoding="utf-8")

    _cleanup_intermediate_files(temp_markdown_path, [mmd_path, png_path], keep_intermediate=False)

    assert not temp_markdown_path.exists()
    assert not mmd_path.exists()
    assert not png_path.exists()
