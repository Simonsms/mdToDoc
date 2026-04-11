from pathlib import Path

from src.md_to_doc.cli import build_parser
from src.md_to_doc.environment import (
    check_pandoc,
    local_pandoc_candidates,
    project_root,
    resolve_tool_path,
    run_checks,
)
from src.md_to_doc.pandoc_converter import build_pandoc_command, run_pandoc
from src.md_to_doc.pandoc_converter import build_pandoc_env, load_mapping_config
from src.md_to_doc.preprocessor import (
    apply_heading_numbering,
    clean_special_symbols,
    extract_document_topic,
    replace_mermaid_blocks_with_assets,
    strip_horizontal_rules,
    strip_manual_toc,
)
from src.md_to_doc.reporter import (
    ReportItem,
    format_exception_message,
    format_report_item,
)
from src.md_to_doc.paths import (
    build_filter_path,
    build_cli_config_path,
    build_cli_temp_root,
)
from src.md_to_doc.scanner import scan_inputs
from src.md_to_doc.word_postprocess import (
    build_post_process_options,
    post_process_docx,
)


def _emit_cli_line(message: str) -> None:
    print(message, flush=True)


def _handle_check(args) -> int:
    root = project_root()
    results = run_checks(
        template_path=Path(args.template) if args.template else None,
        config_path=_resolve_config_path(args.config, root),
    )
    has_required_failure = False
    for result in results:
        status = "OK" if result.ok else "FAIL"
        _emit_cli_line(f"{result.name}: {status} - {result.detail}")
        if result.required and not result.ok:
            has_required_failure = True
    return 1 if has_required_failure else 0


def _build_output_path(
    source_path: Path,
    output_target: Path,
    relative_path: Path | None = None,
) -> Path:
    if output_target.suffix.lower() == ".docx":
        return output_target
    target_relative_path = (relative_path or Path(source_path.name)).with_suffix(".docx")
    return output_target / target_relative_path


def _ensure_output_directory(output_target: Path) -> None:
    target_directory = (
        output_target.parent
        if output_target.suffix.lower() == ".docx"
        else output_target
    )
    target_directory.mkdir(parents=True, exist_ok=True)


def _validate_output_target(tasks, output_target: Path) -> None:
    if output_target.suffix.lower() == ".docx" and len(tasks) > 1:
        raise ValueError("cannot use a single .docx output path for multiple inputs")


def _resolve_config_path(config: str | None, root: Path | None = None) -> Path:
    return build_cli_config_path(config, root or project_root())


def _resolve_filter_path(root: Path | None = None) -> Path:
    return build_filter_path(root or project_root())


def _resolve_temp_root(temp_dir: str | None) -> Path | None:
    return build_cli_temp_root(temp_dir)


def _resolve_special_symbols(mapping_config: dict) -> list[str]:
    return list(
        mapping_config.get("content_rules", {})
        .get("text_cleanup", {})
        .get("remove_symbols", [])
    )


def _resolve_toc_title(
    markdown_text: str,
    source_path: Path,
    mapping_config: dict,
) -> str | None:
    document_options = mapping_config.get("document", {})
    if document_options.get("toc_title_mode") == "document_topic":
        return extract_document_topic(markdown_text, fallback_name=source_path.stem)
    if "toc_title" in document_options:
        return str(document_options.get("toc_title") or "")
    return None


def _cleanup_intermediate_files(
    temp_markdown_path: Path,
    generated_assets: list[Path],
    keep_intermediate: bool,
) -> None:
    if keep_intermediate:
        return

    if temp_markdown_path.exists():
        temp_markdown_path.unlink()

    for asset_path in generated_assets:
        if asset_path.exists():
            asset_path.unlink()

    for directory in {
        asset_path.parent for asset_path in generated_assets
    } | {temp_markdown_path.parent}:
        try:
            directory.rmdir()
        except OSError:
            pass


def _handle_convert(args) -> int:
    root = project_root()
    input_path = Path(args.input)
    template_path = Path(args.template)
    output_target = Path(args.output)
    config_path = _resolve_config_path(args.config, root)
    filter_path = _resolve_filter_path(root)
    temp_root = _resolve_temp_root(args.temp_dir)

    if not template_path.exists():
        _emit_cli_line(
            format_report_item(
                ReportItem(
                    file_name=input_path.name,
                    stage="convert",
                    status="fail",
                    message=f"template not found: {template_path}",
                )
            )
        )
        return 1

    pandoc_check = check_pandoc()
    if not pandoc_check.ok:
        _emit_cli_line(
            format_report_item(
                ReportItem(
                    file_name=input_path.name,
                    stage="pandoc",
                    status="fail",
                    message=pandoc_check.detail,
                )
            )
        )
        return 1
    pandoc_path = resolve_tool_path("pandoc", local_pandoc_candidates())
    if pandoc_path is None:
        _emit_cli_line(
            format_report_item(
                ReportItem(
                    file_name=input_path.name,
                    stage="pandoc",
                    status="fail",
                    message="pandoc path resolution failed",
                )
            )
        )
        return 1
    mapping_config = load_mapping_config(config_path)
    pandoc_env = build_pandoc_env(mapping_config)
    post_process_options = build_post_process_options(
        mapping_config.get("post_process", {})
    )

    tasks = scan_inputs(input_path, recursive=args.recursive, temp_root=temp_root)
    try:
        _validate_output_target(tasks, output_target)
    except ValueError as error:
        _emit_cli_line(
            format_report_item(
                ReportItem(
                    file_name=input_path.name,
                    stage="convert",
                    status="fail",
                    message=str(error),
                )
            )
        )
        return 1
    _ensure_output_directory(output_target)
    success_count = 0
    failure_count = 0

    for task in tasks:
        task.temp_dir.mkdir(parents=True, exist_ok=True)
        temp_markdown_path = task.temp_dir / f"{task.source_path.stem}.preprocessed.md"
        output_path = _build_output_path(
            task.source_path,
            output_target,
            task.relative_path,
        )
        generated_assets: list[Path] = []
        current_stage = "convert"
        try:
            _emit_cli_line(
                format_report_item(
                    ReportItem(
                        file_name=task.source_path.name,
                        stage="convert",
                        status="running",
                        message="开始处理",
                    )
                )
            )
            markdown_text = task.source_path.read_text(encoding="utf-8")
            markdown_text = clean_special_symbols(
                markdown_text,
                allow_special_symbols=bool(
                    mapping_config.get("document", {}).get("allow_special_symbols", False)
                ),
                configured_symbols=_resolve_special_symbols(mapping_config),
            )
            markdown_text = strip_horizontal_rules(markdown_text)
            if mapping_config.get("document", {}).get("replace_manual_toc"):
                markdown_text = strip_manual_toc(markdown_text)
            markdown_text = apply_heading_numbering(
                markdown_text,
                mode=str(mapping_config.get("document", {}).get("heading_numbering", "off")),
            )
            preprocessed_markdown, generated_assets = replace_mermaid_blocks_with_assets(
                markdown_text,
                task.temp_dir / "mermaid",
            )
            temp_markdown_path.write_text(preprocessed_markdown, encoding="utf-8")

            _ensure_output_directory(output_path)
            current_stage = "pandoc"
            command = build_pandoc_command(
                pandoc_path=pandoc_path,
                source_path=temp_markdown_path,
                output_path=output_path,
                template_path=template_path,
                filter_path=filter_path,
                document_options=mapping_config.get("document", {}),
                toc_title=_resolve_toc_title(
                    preprocessed_markdown,
                    task.source_path,
                    mapping_config,
                ),
            )
            run_pandoc(command, extra_env=pandoc_env)

            if not args.disable_word_postprocess:
                current_stage = "word-postprocess"
                post_process_docx(output_path, post_process_options)
        except Exception as error:
            failure_count += 1
            _emit_cli_line(
                format_report_item(
                    ReportItem(
                        file_name=task.source_path.name,
                        stage=current_stage,
                        status="fail",
                        message=format_exception_message(error),
                    )
                )
            )
        else:
            success_count += 1
            _emit_cli_line(
                format_report_item(
                    ReportItem(
                        file_name=task.source_path.name,
                        stage="convert",
                        status="ok",
                        message=str(output_path),
                    )
                )
            )
        finally:
            _cleanup_intermediate_files(
                temp_markdown_path,
                generated_assets,
                keep_intermediate=args.keep_intermediate,
            )

    _emit_cli_line(
        format_report_item(
            ReportItem(
                file_name="summary",
                stage="convert",
                status="ok" if failure_count == 0 else "fail",
                message=(
                    f"total={len(tasks)}, succeeded={success_count}, failed={failure_count}"
                ),
            )
        )
    )
    return 1 if failure_count else 0


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    if args.command == "check":
        return _handle_check(args)
    if args.command == "convert":
        return _handle_convert(args)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
