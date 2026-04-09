from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class PostProcessOptions:
    update_fields: bool = True
    update_toc: bool = True
    center_images: bool = True
    fit_wide_tables: bool = True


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

        document.Save()
    finally:
        if document is not None:
            document.Close(SaveChanges=False)
        word.Quit()
