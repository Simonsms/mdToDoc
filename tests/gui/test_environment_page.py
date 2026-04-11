from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel, QPushButton

from src.md_to_doc.gui.pages.environment_page import EnvironmentPage
from src.md_to_doc.gui.services.check_service import (
    CheckInitialViewModel,
    CheckItemViewModel,
    CheckResultViewModel,
    CheckStaticItemViewModel,
)
from src.md_to_doc.gui.widgets.status_card import StatusCard


class FakeCheckService:
    def __init__(self) -> None:
        self._read_log_text = lambda: ""
        self.log_before_run: str | None = None

    def bind_log_reader(self, reader):
        self._read_log_text = reader

    def get_initial_view_model(self) -> CheckInitialViewModel:
        return CheckInitialViewModel(
            items=[
                CheckStaticItemViewModel(
                    key="pandoc", title="Pandoc", status="pending", detail="等待执行环境检查"
                ),
                CheckStaticItemViewModel(
                    key="python", title="Python 运行时", status="pending", detail="等待执行环境检查"
                ),
                CheckStaticItemViewModel(
                    key="word", title="Microsoft Word", status="pending", detail="等待执行环境检查"
                ),
                CheckStaticItemViewModel(
                    key="vsto", title="VSTO 组件", status="pending", detail="等待执行环境检查"
                ),
                CheckStaticItemViewModel(
                    key="template", title="模板目录", status="pending", detail="等待执行环境检查"
                ),
            ]
        )

    def run_check(self) -> CheckResultViewModel:
        self.log_before_run = self._read_log_text()
        return CheckResultViewModel(
            items=[
                CheckItemViewModel(
                    key="pandoc", status="success", detail="OK - path E:\\tools\\pandoc.exe"
                ),
                CheckItemViewModel(
                    key="python",
                    status="success",
                    detail="OK - path E:\\md_doc\\.venv\\Scripts\\python.exe",
                ),
                CheckItemViewModel(
                    key="word", status="success", detail="OK - path C:\\Office\\WINWORD.EXE"
                ),
                CheckItemViewModel(key="vsto", status="failed", detail="FAILED - missing"),
                CheckItemViewModel(
                    key="template", status="success", detail="OK - path E:\\md_doc\\templates"
                ),
            ],
            diagnostics="Pandoc: OK - path E:\\tools\\pandoc.exe",
            logs=["[CHECK] pandoc: OK - path E:\\tools\\pandoc.exe"],
        )


def test_environment_page_runs_check_and_replaces_log_output(qtbot):
    check_service = FakeCheckService()
    page = EnvironmentPage(check_service=check_service)
    qtbot.addWidget(page)
    check_service.bind_log_reader(lambda: page.find_log_text().toPlainText())

    button = page.findChild(QPushButton, "run_check_button")
    assert button is not None
    assert button.text() == "执行环境检查"

    cards = page.findChildren(StatusCard)
    assert len(cards) == 5
    assert any(card.status_text() == "等待检查" for card in cards)

    page.find_log_text().setPlainText("outdated log line")
    qtbot.mouseClick(button, Qt.MouseButton.LeftButton)
    assert check_service.log_before_run == ""
    first_log_text = page.find_log_text().toPlainText()
    assert "[CHECK]" in first_log_text
    assert "outdated log line" not in first_log_text
    assert any(card.status_text() != "等待检查" for card in cards)

    qtbot.mouseClick(button, Qt.MouseButton.LeftButton)
    second_log_text = page.find_log_text().toPlainText()
    assert second_log_text == first_log_text


def test_environment_page_uses_high_fidelity_header_copy(qtbot):
    page = EnvironmentPage(check_service=FakeCheckService())
    qtbot.addWidget(page)

    labels = {label.text() for label in page.findChildren(QLabel)}

    assert "环境检查" in labels
    assert "诊断当前运行环境以确保文档转换流程顺畅" in labels
