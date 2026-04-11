from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel

from src.md_to_doc.gui.models import HistoryRecord
from src.md_to_doc.gui.pages.history_page import HistoryPage


def test_history_page_renders_records_and_emits_actions(qtbot):
    page = HistoryPage()
    qtbot.addWidget(page)
    records = [
        HistoryRecord(
            created_at="2026-04-10 23:10:00",
            status="成功",
            mode="directory",
            source_path="E:/docs",
            template_path="E:/tpl/template.docx",
            output_path="E:/out",
            config_path="E:/config/mapping.yaml",
            recursive=True,
            keep_intermediate=False,
            disable_word_postprocess=False,
        )
    ]
    page.set_records(records)

    opened = []
    restored = []
    page.open_output_requested.connect(opened.append)
    page.restore_requested.connect(restored.append)

    page.table().selectRow(0)
    qtbot.mouseClick(page.open_output_button(), Qt.MouseButton.LeftButton)
    qtbot.mouseClick(page.restore_button(), Qt.MouseButton.LeftButton)

    assert page.table().rowCount() == 1
    assert page.table().item(0, 1).text() == "批量目录"
    assert page.table().item(0, 4).text() == "成功"
    assert opened == ["E:/out"]
    assert len(restored) == 1
    assert restored[0].source_path == "E:/docs"


def test_history_page_uses_desktop_copy(qtbot):
    page = HistoryPage()
    qtbot.addWidget(page)

    labels = {label.text() for label in page.findChildren(QLabel)}

    assert "历史记录" in labels
    assert "查看最近转换任务，并把历史参数一键回填到工作台。" in labels
