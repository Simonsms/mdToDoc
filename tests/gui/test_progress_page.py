from PySide6.QtCore import Qt
from PySide6.QtWidgets import QTableWidget, QLabel

from src.md_to_doc.gui.pages.progress_page import ProgressPage
from src.md_to_doc.gui.services.conversion_service import FileStatusUpdate


def test_progress_page_appends_logs(qtbot):
    page = ProgressPage()
    qtbot.addWidget(page)
    page.append_log("INFO test")
    assert "INFO test" in page.log_text()


def test_progress_page_cancel_button_invokes_callback(qtbot):
    called = {"value": False}

    page = ProgressPage(on_cancel=lambda: called.__setitem__("value", True))
    qtbot.addWidget(page)
    qtbot.mouseClick(page.cancel_button, Qt.MouseButton.LeftButton)

    assert called["value"] is True


def test_progress_page_tracks_task_summary_and_updates_existing_rows(qtbot):
    page = ProgressPage()
    qtbot.addWidget(page)

    page.begin_task("docs", ["a.md", "b.md"])
    page.append_update(
        FileStatusUpdate(file_name="a.md", status="running", message="starting")
    )
    page.append_update(
        FileStatusUpdate(file_name="a.md", status="success", message="E:\\out\\a.docx")
    )
    page.append_update(
        FileStatusUpdate(file_name="b.md", status="failed", message="template missing")
    )

    assert page.task_name_text() == "当前任务：docs"
    assert page.progress_text() == "完成 2 / 2"
    assert page.status_text() == "成功 1 | 失败 1 | 运行中 0 | 排队中 0"
    assert page.progress_value() == 100
    assert page.table_row_count() == 2
    assert page.table_cell_text(0, 0) == "a.md"
    assert page.table_cell_text(0, 1) == "成功"
    assert page.table_cell_text(1, 0) == "b.md"
    assert page.table_cell_text(1, 1) == "失败"


def test_progress_page_begin_task_resets_previous_logs_and_rows(qtbot):
    page = ProgressPage()
    qtbot.addWidget(page)

    page.append_log("old log")
    page.append_update(
        FileStatusUpdate(file_name="a.md", status="success", message="old result")
    )

    page.begin_task("next-task")

    assert page.log_text() == ""
    assert page.table_row_count() == 0
    assert page.task_name_text() == "当前任务：next-task"


def test_progress_page_begin_task_prefills_pending_items_and_progress(qtbot):
    page = ProgressPage()
    qtbot.addWidget(page)

    page.begin_task("batch", ["a.md", "b.md", "c.md"])

    assert page.progress_text() == "完成 0 / 3"
    assert page.status_text() == "成功 0 | 失败 0 | 运行中 0 | 排队中 3"
    assert page.progress_value() == 0
    assert page.table_row_count() == 3
    assert page.table_cell_text(0, 1) == "排队中"


def test_progress_page_uses_header_copy_for_desktop_layout(qtbot):
    page = ProgressPage()
    qtbot.addWidget(page)

    labels = {label.text() for label in page.findChildren(QLabel)}

    assert "批量进度" in labels
    assert "查看批量转换状态、阶段日志和最终结果收口。" in labels


def test_progress_page_configures_task_table_for_readable_full_width_layout(qtbot):
    page = ProgressPage()
    qtbot.addWidget(page)

    table = page.findChild(QTableWidget)

    assert table is not None
    assert table.verticalHeader().isVisible() is False
    assert table.horizontalHeader().stretchLastSection() is True
    assert table.isCornerButtonEnabled() is False
