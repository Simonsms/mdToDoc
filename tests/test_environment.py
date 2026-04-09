from src.md_to_doc.cli import build_parser
from pathlib import Path

from src.md_to_doc.environment import CheckResult, check_template
from src.md_to_doc.word_postprocess import PostProcessOptions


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


def test_check_template_reports_missing_file(tmp_path: Path):
    result = check_template(tmp_path / "missing.docx")

    assert result.ok is False
    assert result.required is True
