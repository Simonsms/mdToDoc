from dataclasses import dataclass
from pathlib import Path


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
            heading_styles = {"heading 1", "heading 2", "heading 3", "heading 4"}
            for paragraph in document.Paragraphs:
                style_name = ""
                try:
                    style_name = str(paragraph.Range.Style.NameLocal).lower()
                except Exception:
                    style_name = ""

                if style_name in heading_styles:
                    if options.keep_heading_with_next:
                        paragraph.Format.KeepWithNext = True
                        paragraph.Format.KeepTogether = True
                    if (
                        options.page_break_before_heading_1
                        and style_name == "heading 1"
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
