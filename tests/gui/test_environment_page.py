from PySide6.QtCore import Qt
from PySide6.QtWidgets import QPushButton

from src.md_to_doc.gui.pages.environment_page import EnvironmentPage
from src.md_to_doc.gui.services.check_service import CheckItemViewModel, CheckResultViewModel
from src.md_to_doc.gui.widgets.status_card import StatusCard


class FakeCheckService:
    def get_initial_items(self) -> list[CheckItemViewModel]:
        return [
            CheckItemViewModel(key="pandoc", status="pending", detail="等待执行环境检查"),
            CheckItemViewModel(key="python", status="pending", detail="等待执行环境检查"),
            CheckItemViewModel(key="word", status="pending", detail="等待执行环境检查"),
            CheckItemViewModel(key="vsto", status="pending", detail="等待执行环境检查"),
            CheckItemViewModel(key="template", status="pending", detail="等待执行环境检查"),
        ]

    def run_check(self) -> CheckResultViewModel:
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
    page = EnvironmentPage(check_service=FakeCheckService())
    qtbot.addWidget(page)

    button = page.findChild(QPushButton, "run_check_button")
    assert button is not None
    assert button.text() == "执行环境检查"

    cards = page.findChildren(StatusCard)
    assert len(cards) == 5
    assert any(card.status_text() == "状态: 待检查" for card in cards)

    qtbot.mouseClick(button, Qt.MouseButton.LeftButton)
    first_log_text = page.find_log_text().toPlainText()
    assert "[CHECK]" in first_log_text
    assert any(card.status_text() != "状态: 待检查" for card in cards)

    qtbot.mouseClick(button, Qt.MouseButton.LeftButton)
    second_log_text = page.find_log_text().toPlainText()
    assert second_log_text == first_log_text
