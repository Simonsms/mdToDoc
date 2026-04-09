from dataclasses import dataclass
from pathlib import Path

HEADING_STYLE_NAMES = {
    1: {"heading 1", "标题 1"},
    2: {"heading 2", "标题 2"},
    3: {"heading 3", "标题 3"},
    4: {"heading 4", "标题 4"},
}


@dataclass(slots=True)
class PostProcessOptions:
    update_fields: bool = True
    update_toc: bool = True
    center_images: bool = True
    fit_wide_tables: bool = True
    keep_heading_with_next: bool = True
    keep_table_rows_together: bool = True
    page_break_before_heading_1: bool = False


def build_post_process_options(config: dict | None) -> PostProcessOptions:
    config = config or {}
    return PostProcessOptions(
        update_fields=bool(config.get("update_fields", True)),
        update_toc=bool(config.get("update_toc", True)),
        center_images=bool(config.get("center_images", True)),
        fit_wide_tables=bool(config.get("fit_wide_tables", True)),
        keep_heading_with_next=bool(config.get("keep_heading_with_next", True)),
        keep_table_rows_together=bool(config.get("keep_table_rows_together", True)),
        page_break_before_heading_1=bool(config.get("page_break_before_heading_1", False)),
    )


def _normalize_style_name(style_name: str) -> str:
    return " ".join(style_name.strip().lower().split())


def _extract_style_names(paragraph) -> set[str]:
    style_names: set[str] = set()
    try:
        style = paragraph.Range.Style
    except Exception:
        return style_names

    for attr_name in ("NameLocal", "Name"):
        try:
            raw_name = getattr(style, attr_name)
        except Exception:
            continue
        if raw_name is None:
            continue
        normalized = _normalize_style_name(str(raw_name))
        if normalized:
            style_names.add(normalized)

    return style_names


def _match_heading_level(paragraph) -> int | None:
    style_names = _extract_style_names(paragraph)
    for level, candidates in HEADING_STYLE_NAMES.items():
        if style_names & candidates:
            return level
    return None


def post_process_docx(docx_path: Path, options: PostProcessOptions) -> None:
    if not docx_path.exists():
        raise FileNotFoundError(docx_path)

    from win32com.client import DispatchEx

    word = DispatchEx("Word.Application")
    word.Visible = False
    word.DisplayAlerts = 0
    document = None

    try:
        document = word.Documents.Open(
            str(docx_path.resolve()),
            ReadOnly=False,
            AddToRecentFiles=False,
        )

        if options.update_toc:
            for toc in document.TablesOfContents:
                toc.Update()

        if options.update_fields:
            for story_range in document.StoryRanges:
                story_range.Fields.Update()
            document.Fields.Update()

        if options.center_images:
            for inline_shape in document.InlineShapes:
                inline_shape.Range.ParagraphFormat.Alignment = 1

        if options.fit_wide_tables:
            for table in document.Tables:
                table.AutoFitBehavior(2)
                if options.keep_table_rows_together:
                    for row in table.Rows:
                        row.AllowBreakAcrossPages = 0

        if options.keep_heading_with_next or options.page_break_before_heading_1:
            for paragraph in document.Paragraphs:
                heading_level = _match_heading_level(paragraph)
                if heading_level is not None:
                    if options.keep_heading_with_next:
                        paragraph.Format.KeepWithNext = True
                        paragraph.Format.KeepTogether = True
                    if (
                        options.page_break_before_heading_1
                        and heading_level == 1
                        and paragraph.Range.Start > document.Content.Start
                    ):
                        paragraph.Format.PageBreakBefore = True

        document.Save()
    finally:
        if document is not None:
            try:
                document.Close(SaveChanges=False)
            except Exception:
                pass
        try:
            word.Quit()
        except Exception:
            pass
