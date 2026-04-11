import pytest
from types import SimpleNamespace
from pathlib import Path

from main import (
    _handle_convert,
    _build_output_path,
    _cleanup_intermediate_files,
    _emit_cli_line,
    _ensure_output_directory,
    _resolve_config_path,
    _resolve_filter_path,
    _resolve_toc_title,
    _validate_output_target,
)
from src.md_to_doc.models import ConversionTask
from src.md_to_doc.environment import project_root


@pytest.fixture
def mock_convert_dependencies(monkeypatch, tmp_path: Path):
    def factory(tasks: list[ConversionTask]) -> None:
        monkeypatch.setattr("main.project_root", lambda: tmp_path)
        monkeypatch.setattr(
            "main.check_pandoc",
            lambda: SimpleNamespace(ok=True, detail="ok"),
        )
        monkeypatch.setattr(
            "main.resolve_tool_path",
            lambda *_args, **_kwargs: tmp_path / "pandoc.exe",
        )
        monkeypatch.setattr(
            "main.load_mapping_config",
            lambda _path: {"document": {}, "post_process": {}},
        )
        monkeypatch.setattr("main.build_pandoc_env", lambda _config: {})
        monkeypatch.setattr("main.build_post_process_options", lambda _config: object())
        monkeypatch.setattr("main.scan_inputs", lambda *_args, **_kwargs: tasks)
        monkeypatch.setattr("main.clean_special_symbols", lambda text, **_kwargs: text)
        monkeypatch.setattr("main.strip_horizontal_rules", lambda text: text)
        monkeypatch.setattr("main.strip_manual_toc", lambda text: text)
        monkeypatch.setattr("main.apply_heading_numbering", lambda text, **_kwargs: text)
        monkeypatch.setattr(
            "main.replace_mermaid_blocks_with_assets",
            lambda markdown_text, _asset_dir: (markdown_text, []),
        )
        monkeypatch.setattr(
            "main.build_pandoc_command",
            lambda **kwargs: kwargs["output_path"],
        )

    return factory


def _build_convert_args(
    input_path: Path,
    template_path: Path,
    output_path: Path,
):
    return SimpleNamespace(
        input=str(input_path),
        template=str(template_path),
        output=str(output_path),
        config=None,
        temp_dir=None,
        recursive=True,
        keep_intermediate=False,
        disable_word_postprocess=False,
    )


def test_build_output_path_returns_file_path_when_output_is_docx(tmp_path: Path):
    source_path = tmp_path / "demo.md"
    output_target = tmp_path / "result.docx"

    output_path = _build_output_path(
        source_path,
        output_target,
        Path("demo.md"),
    )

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
            relative_path=Path("a.md"),
        ),
        ConversionTask(
            source_path=tmp_path / "b.md",
            temp_dir=tmp_path / ".tmp",
            relative_path=Path("b.md"),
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


def test_emit_cli_line_forces_flush(monkeypatch):
    captured = {}

    def fake_print(message, *, flush):
        captured["message"] = message
        captured["flush"] = flush

    monkeypatch.setattr("builtins.print", fake_print)

    _emit_cli_line("summary | convert | ok | total=1, succeeded=1, failed=0")

    assert captured == {
        "message": "summary | convert | ok | total=1, succeeded=1, failed=0",
        "flush": True,
    }


def test_handle_convert_continues_after_task_failure_and_returns_one(
    tmp_path: Path,
    monkeypatch,
    capsys,
    mock_convert_dependencies,
):
    input_root = tmp_path / "input"
    output_root = tmp_path / "output"
    template_path = tmp_path / "template.docx"
    template_path.write_text("template", encoding="utf-8")

    first_source = input_root / "a.md"
    second_source = input_root / "nested" / "b.md"
    first_source.parent.mkdir(parents=True)
    second_source.parent.mkdir(parents=True)
    first_source.write_text("# a", encoding="utf-8")
    second_source.write_text("# b", encoding="utf-8")

    tasks = [
        ConversionTask(
            source_path=first_source,
            temp_dir=tmp_path / "temp" / "a",
            relative_path=Path("a.md"),
        ),
        ConversionTask(
            source_path=second_source,
            temp_dir=tmp_path / "temp" / "nested" / "b",
            relative_path=Path("nested") / "b.md",
        ),
    ]
    pandoc_calls: list[Path] = []
    post_process_calls: list[Path] = []

    mock_convert_dependencies(tasks)

    def fake_run_pandoc(command, extra_env):
        pandoc_calls.append(command)
        if command.name == "a.docx":
            raise RuntimeError("pandoc failed for a")
        command.write_text("docx", encoding="utf-8")

    def fake_post_process(docx_path, _options):
        post_process_calls.append(docx_path)

    monkeypatch.setattr("main.run_pandoc", fake_run_pandoc)
    monkeypatch.setattr("main.post_process_docx", fake_post_process)

    exit_code = _handle_convert(_build_convert_args(input_root, template_path, output_root))
    captured = capsys.readouterr()

    assert exit_code == 1
    assert pandoc_calls == [output_root / "a.docx", output_root / "nested" / "b.docx"]
    assert post_process_calls == [output_root / "nested" / "b.docx"]
    assert "a.md | pandoc | fail | pandoc failed for a" in captured.out
    assert "b.md | convert | ok |" in captured.out
    assert "summary | convert | fail | total=2, succeeded=1, failed=1" in captured.out


def test_handle_convert_returns_zero_when_all_tasks_succeed(
    tmp_path: Path,
    monkeypatch,
    capsys,
    mock_convert_dependencies,
):
    input_root = tmp_path / "input"
    output_root = tmp_path / "output"
    template_path = tmp_path / "template.docx"
    template_path.write_text("template", encoding="utf-8")

    source_path = input_root / "demo.md"
    source_path.parent.mkdir(parents=True)
    source_path.write_text("# demo", encoding="utf-8")

    tasks = [
        ConversionTask(
            source_path=source_path,
            temp_dir=tmp_path / "temp" / "demo",
            relative_path=Path("demo.md"),
        )
    ]

    mock_convert_dependencies(tasks)
    monkeypatch.setattr(
        "main.run_pandoc",
        lambda command, extra_env: command.write_text("docx", encoding="utf-8"),
    )
    monkeypatch.setattr("main.post_process_docx", lambda *_args, **_kwargs: None)

    exit_code = _handle_convert(_build_convert_args(input_root, template_path, output_root))
    captured = capsys.readouterr()

    assert exit_code == 0
    assert "demo.md | convert | running | 开始处理" in captured.out
    assert captured.out.index("demo.md | convert | running | 开始处理") < captured.out.index(
        "demo.md | convert | ok |"
    )
    assert "summary | convert | ok | total=1, succeeded=1, failed=0" in captured.out
