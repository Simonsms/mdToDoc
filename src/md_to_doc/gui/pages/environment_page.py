from PySide6.QtWidgets import QGridLayout, QLabel, QPlainTextEdit, QVBoxLayout, QWidget

from ..services.check_service import CHECK_LABELS, CheckService
from ..widgets.page_header import PageHeader
from ..widgets.status_card import StatusCard


class EnvironmentPage(QWidget):
    def __init__(
        self, check_service: CheckService | None = None, parent: QWidget | None = None
    ) -> None:
        super().__init__(parent)
        self._check_service = check_service or CheckService()
        self._cards: dict[str, StatusCard] = {}

        self._header = PageHeader(
            title="环境检查",
            subtitle="检查 Pandoc、Python、Word 及模板环境。",
            button_text="执行环境检查",
            parent=self,
        )
        self._header.action_button.setObjectName("run_check_button")
        self._header.action_button.clicked.connect(self._run_check)

        cards_layout = QGridLayout()
        initial_items = self._check_service.get_initial_items()
        for index, item in enumerate(initial_items):
            card = StatusCard(
                title=CHECK_LABELS.get(item.key, item.key),
                status=item.status,
                detail=item.detail,
                parent=self,
            )
            self._cards[item.key] = card
            cards_layout.addWidget(card, index // 2, index % 2)

        self._diagnostic_text = QPlainTextEdit(self)
        self._diagnostic_text.setObjectName("diagnostic_text")
        self._diagnostic_text.setReadOnly(True)
        self._diagnostic_text.setPlaceholderText("诊断详情将在检查后显示。")

        self._log_text = QPlainTextEdit(self)
        self._log_text.setObjectName("check_log_text")
        self._log_text.setReadOnly(True)
        self._log_text.setPlaceholderText("检查日志输出。")

        layout = QVBoxLayout(self)
        layout.addWidget(self._header)
        layout.addLayout(cards_layout)
        layout.addWidget(QLabel("诊断详情", self))
        layout.addWidget(self._diagnostic_text)
        layout.addWidget(QLabel("检查日志", self))
        layout.addWidget(self._log_text)

    def _run_check(self) -> None:
        result = self._check_service.run_check()
        self._log_text.clear()
        for item in result.items:
            card = self._cards.get(item.key)
            if card is None:
                continue
            card.update_content(status=item.status, detail=item.detail)

        self._diagnostic_text.setPlainText(result.diagnostics)
        for line in result.logs:
            self._log_text.appendPlainText(line)

    def find_log_text(self) -> QPlainTextEdit:
        return self._log_text
