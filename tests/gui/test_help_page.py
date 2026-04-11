from PySide6.QtWidgets import QLabel

from src.md_to_doc.gui.pages.help_page import HelpPage


def test_help_page_contains_core_usage_copy(qtbot):
    page = HelpPage()
    qtbot.addWidget(page)

    labels = {label.text() for label in page.findChildren(QLabel)}

    assert "使用说明" in labels
    assert "单文件转换" in labels
    assert "批量目录转换" in labels
    assert "环境检查" in labels
    assert "python main.py convert --input demo.md --output output --template docTemplate/template.docx" in labels
