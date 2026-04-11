from pathlib import Path

from PySide6.QtCore import QMimeData, QPointF, Qt, QUrl
from PySide6.QtGui import QDragEnterEvent, QDropEvent
from PySide6.QtWidgets import QLabel, QRadioButton

from src.md_to_doc.gui.pages.workspace_page import WorkspacePage


def test_workspace_page_disables_start_when_required_fields_missing(qtbot):
    page = WorkspacePage()
    qtbot.addWidget(page)

    assert page.start_button().isEnabled() is False
    assert "请输入 Markdown 输入路径" in page.validation_message()


def test_workspace_page_enables_start_when_required_fields_are_valid(qtbot, tmp_path):
    source_file = tmp_path / "demo.md"
    template_file = tmp_path / "template.docx"
    output_dir = tmp_path / "output"
    source_file.write_text("# demo", encoding="utf-8")
    template_file.write_text("template", encoding="utf-8")
    output_dir.mkdir()

    page = WorkspacePage()
    qtbot.addWidget(page)
    page.set_mode("single_file")
    page.set_source_path(str(source_file))
    page.set_template_path(str(template_file))
    page.set_output_path(str(output_dir))

    assert page.start_button().isEnabled() is True
    assert page.validation_message() == "已准备好开始转换"


def test_workspace_page_disables_recursive_option_in_single_file_mode(qtbot):
    page = WorkspacePage()
    qtbot.addWidget(page)

    page.set_mode("single_file")
    assert page.option_panel().recursive_checkbox.isEnabled() is False
    assert page.option_panel().recursive_checkbox.isChecked() is False

    page.set_mode("directory")
    assert page.option_panel().recursive_checkbox.isEnabled() is True


def test_workspace_page_emits_conversion_request_on_start(qtbot, tmp_path):
    source_dir = tmp_path / "docs"
    template_file = tmp_path / "template.docx"
    output_dir = tmp_path / "out"
    source_dir.mkdir()
    template_file.write_text("template", encoding="utf-8")
    output_dir.mkdir()

    page = WorkspacePage()
    qtbot.addWidget(page)
    page.set_mode("directory")
    page.set_source_path(str(source_dir))
    page.set_template_path(str(template_file))
    page.set_output_path(str(output_dir))
    page.option_panel().recursive_checkbox.setChecked(True)

    captured = []
    page.conversion_requested.connect(captured.append)

    qtbot.mouseClick(page.start_button(), Qt.MouseButton.LeftButton)

    assert len(captured) == 1
    request = captured[0]
    assert request.mode == "directory"
    assert request.source_path == str(source_dir)
    assert request.recursive is True


def test_workspace_page_uses_desktop_copy_for_header_and_mode_selector(qtbot):
    page = WorkspacePage()
    qtbot.addWidget(page)

    labels = {label.text() for label in page.findChildren(QLabel)}
    mode_labels = {button.text() for button in page.findChildren(QRadioButton)}

    assert "转换工作台" in labels
    assert "从当前工作区发起真实 Markdown 转 Word 转换。" in labels
    assert mode_labels == {"单文件转换", "批量目录转换"}


def test_workspace_page_source_browse_button_picks_file_in_single_mode(
    qtbot, tmp_path, monkeypatch
):
    source_file = tmp_path / "demo.md"
    source_file.write_text("# demo", encoding="utf-8")
    page = WorkspacePage()
    qtbot.addWidget(page)

    monkeypatch.setattr(
        "src.md_to_doc.gui.pages.workspace_page.QFileDialog.getOpenFileName",
        lambda *args, **kwargs: (str(source_file), "Markdown Files (*.md)"),
    )

    qtbot.mouseClick(page.source_picker_button(), Qt.MouseButton.LeftButton)

    assert Path(page.source_path()) == source_file


def test_workspace_page_accepts_drop_for_source_path_in_single_mode(qtbot, tmp_path):
    source_file = tmp_path / "demo.md"
    source_file.write_text("# demo", encoding="utf-8")
    page = WorkspacePage()
    qtbot.addWidget(page)

    mime_data = QMimeData()
    mime_data.setUrls([QUrl.fromLocalFile(str(source_file))])
    drag_event = QDragEnterEvent(
        QPointF(10, 10).toPoint(),
        Qt.DropAction.CopyAction,
        mime_data,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )
    drop_event = QDropEvent(
        QPointF(10, 10),
        Qt.DropAction.CopyAction,
        mime_data,
        Qt.MouseButton.LeftButton,
        Qt.KeyboardModifier.NoModifier,
    )

    page.drop_zone().dragEnterEvent(drag_event)
    page.drop_zone().dropEvent(drop_event)

    assert Path(page.source_path()) == source_file


def test_workspace_page_source_browse_button_picks_directory_in_batch_mode(
    qtbot, tmp_path, monkeypatch
):
    source_dir = tmp_path / "docs"
    source_dir.mkdir()
    page = WorkspacePage()
    qtbot.addWidget(page)
    page.set_mode("directory")

    monkeypatch.setattr(
        "src.md_to_doc.gui.pages.workspace_page.QFileDialog.getExistingDirectory",
        lambda *args, **kwargs: str(source_dir),
    )

    qtbot.mouseClick(page.source_picker_button(), Qt.MouseButton.LeftButton)

    assert Path(page.source_path()) == source_dir
