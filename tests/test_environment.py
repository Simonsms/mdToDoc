from src.md_to_doc.cli import build_parser
from pathlib import Path

from src.md_to_doc.environment import (
    CheckResult,
    WORD_COM_CHECK_TIMEOUT_SECONDS,
    check_word_com,
    local_mermaid_candidates,
    project_root,
    check_template,
    resolve_tool_path,
)
from src.md_to_doc.word_postprocess import (
    PostProcessOptions,
    build_post_process_options,
    post_process_docx,
)


def test_build_parser_has_convert_and_check():
    parser = build_parser()
    subparsers = [
        action
        for action in parser._actions
        if action.__class__.__name__ == "_SubParsersAction"
    ]
    assert subparsers, "subparsers should exist"
    assert "convert" in subparsers[0].choices
    assert "check" in subparsers[0].choices


def test_check_result_marks_success_only_when_all_required_items_pass():
    result = CheckResult(name="pandoc", ok=True, required=True, detail="found")
    assert result.ok is True
    assert result.required is True


def test_post_process_options_default_to_update_fields():
    options = PostProcessOptions()
    assert options.update_fields is True


def test_convert_parser_accepts_input_template_and_output_arguments():
    parser = build_parser()
    args = parser.parse_args(
        [
            "convert",
            "--input",
            "in.md",
            "--template",
            "template.docx",
            "--output",
            "out",
        ]
    )

    assert args.input == "in.md"
    assert args.template == "template.docx"
    assert args.output == "out"
    assert args.config is None


def test_check_template_reports_missing_file(tmp_path: Path):
    result = check_template(tmp_path / "missing.docx")

    assert result.ok is False
    assert result.required is True


def test_resolve_tool_path_prefers_local_candidate(tmp_path: Path):
    local_tool = tmp_path / "tools" / "pandoc" / "pandoc.exe"
    local_tool.parent.mkdir(parents=True)
    local_tool.write_text("", encoding="utf-8")

    resolved = resolve_tool_path(
        tool_name="pandoc",
        local_candidates=[local_tool],
    )

    assert resolved == local_tool


def test_post_process_docx_raises_for_missing_file(tmp_path: Path):
    missing_path = tmp_path / "missing.docx"

    try:
        post_process_docx(missing_path, PostProcessOptions())
    except FileNotFoundError:
        assert True
    else:
        assert False, "expected FileNotFoundError"


def test_build_post_process_options_reads_layout_flags():
    options = build_post_process_options(
        {
            "update_fields": True,
            "update_toc": True,
            "center_images": True,
            "fit_wide_tables": True,
            "keep_heading_with_next": True,
            "keep_table_rows_together": True,
            "page_break_before_heading_1": True,
        }
    )

    assert options.keep_heading_with_next is True
    assert options.keep_table_rows_together is True
    assert options.page_break_before_heading_1 is True


def test_check_word_com_returns_failure_on_timeout(monkeypatch):
    import subprocess

    captured = {}

    def fake_run(*_args, **_kwargs):
        captured["timeout"] = _kwargs["timeout"]
        raise subprocess.TimeoutExpired(cmd="powershell", timeout=_kwargs["timeout"])

    monkeypatch.setattr("src.md_to_doc.environment.subprocess.run", fake_run)

    result = check_word_com()

    assert captured["timeout"] == WORD_COM_CHECK_TIMEOUT_SECONDS
    assert WORD_COM_CHECK_TIMEOUT_SECONDS >= 15
    assert result.ok is False
    assert result.required is True
    assert "timed out" in result.detail


def test_project_root_uses_pyinstaller_bundle_root_when_frozen(monkeypatch, tmp_path):
    executable = tmp_path / "dist" / "mdToDoc.exe"
    executable.parent.mkdir(parents=True)
    executable.write_text("", encoding="utf-8")
    bundle_root = executable.parent / "_internal"
    bundle_root.mkdir()

    monkeypatch.setattr("src.md_to_doc.runtime.sys.frozen", True, raising=False)
    monkeypatch.setattr(
        "src.md_to_doc.runtime.sys.executable",
        str(executable),
        raising=False,
    )
    monkeypatch.setattr(
        "src.md_to_doc.runtime.sys._MEIPASS",
        str(bundle_root),
        raising=False,
    )

    assert project_root() == bundle_root


def test_local_mermaid_candidates_prefers_portable_bundle(monkeypatch, tmp_path):
    monkeypatch.setattr("src.md_to_doc.environment.project_root", lambda: tmp_path)

    candidates = local_mermaid_candidates()

    assert candidates[0] == (
        tmp_path / "tools" / "mermaid-cli" / "node_modules" / ".bin" / "mmdc.cmd"
    )
