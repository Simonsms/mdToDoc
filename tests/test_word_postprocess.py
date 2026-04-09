import sys
import types
from pathlib import Path

from src.md_to_doc.word_postprocess import PostProcessOptions, post_process_docx


class _FakeDocuments:
    def __init__(self, document):
        self._document = document

    def Open(self, *_args, **_kwargs):
        return self._document


class _FakeDocument:
    def __init__(self):
        self.TablesOfContents = []
        self.StoryRanges = []
        self.Fields = types.SimpleNamespace(Update=lambda: None)
        self.InlineShapes = []
        self.Tables = []
        self.Paragraphs = []
        self.Content = types.SimpleNamespace(Start=0)
        self.closed = False
        self.saved = False

    def Save(self):
        self.saved = True

    def Close(self, **_kwargs):
        self.closed = True
        raise RuntimeError("close failed")


class _FakeWord:
    def __init__(self, document):
        self.Documents = _FakeDocuments(document)
        self.Visible = None
        self.DisplayAlerts = None
        self.quit_called = False

    def Quit(self):
        self.quit_called = True


class _FakeParagraph:
    def __init__(self, name_local: str, name: str, start: int):
        style = types.SimpleNamespace(NameLocal=name_local, Name=name)
        self.Range = types.SimpleNamespace(Style=style, Start=start)
        self.Format = types.SimpleNamespace(
            KeepWithNext=False,
            KeepTogether=False,
            PageBreakBefore=False,
        )


def test_post_process_docx_still_quits_word_when_document_close_fails(
    tmp_path: Path,
    monkeypatch,
):
    docx_path = tmp_path / "demo.docx"
    docx_path.write_text("placeholder", encoding="utf-8")

    fake_document = _FakeDocument()
    fake_word = _FakeWord(fake_document)
    fake_client = types.ModuleType("win32com.client")
    fake_client.DispatchEx = lambda _name: fake_word
    fake_win32com = types.ModuleType("win32com")
    fake_win32com.client = fake_client

    monkeypatch.setitem(sys.modules, "win32com", fake_win32com)
    monkeypatch.setitem(sys.modules, "win32com.client", fake_client)

    post_process_docx(
        docx_path,
        PostProcessOptions(
            update_fields=False,
            update_toc=False,
            center_images=False,
            fit_wide_tables=False,
            keep_heading_with_next=False,
            keep_table_rows_together=False,
            page_break_before_heading_1=False,
        ),
    )

    assert fake_document.saved is True
    assert fake_document.closed is True
    assert fake_word.quit_called is True


def test_post_process_docx_matches_heading_styles_by_name_and_name_local(
    tmp_path: Path,
    monkeypatch,
):
    docx_path = tmp_path / "demo.docx"
    docx_path.write_text("placeholder", encoding="utf-8")

    fake_document = _FakeDocument()
    chinese_heading = _FakeParagraph("标题 1", "Heading 1", start=10)
    english_heading = _FakeParagraph("Normal", "Heading 2", start=20)
    fake_document.Paragraphs = [chinese_heading, english_heading]

    fake_word = _FakeWord(fake_document)
    fake_client = types.ModuleType("win32com.client")
    fake_client.DispatchEx = lambda _name: fake_word
    fake_win32com = types.ModuleType("win32com")
    fake_win32com.client = fake_client

    monkeypatch.setitem(sys.modules, "win32com", fake_win32com)
    monkeypatch.setitem(sys.modules, "win32com.client", fake_client)

    post_process_docx(
        docx_path,
        PostProcessOptions(
            update_fields=False,
            update_toc=False,
            center_images=False,
            fit_wide_tables=False,
            keep_heading_with_next=True,
            keep_table_rows_together=False,
            page_break_before_heading_1=True,
        ),
    )

    assert chinese_heading.Format.KeepWithNext is True
    assert chinese_heading.Format.KeepTogether is True
    assert chinese_heading.Format.PageBreakBefore is True
    assert english_heading.Format.KeepWithNext is True
