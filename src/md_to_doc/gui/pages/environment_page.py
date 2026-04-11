from PySide6.QtCore import QDateTime
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QPlainTextEdit,
    QVBoxLayout,
    QWidget,
)

from ..services.check_service import CheckService
from ..widgets.page_header import PageHeader
from ..widgets.status_card import StatusCard


class EnvironmentPage(QWidget):
    def __init__(
        self, check_service: CheckService | None = None, parent: QWidget | None = None
    ) -> None:
        super().__init__(parent)
        self.setObjectName("pageSurface")
        self._check_service = check_service or CheckService()
        self._cards: dict[str, StatusCard] = {}

        self._header = PageHeader(
            title="环境检查",
            subtitle="诊断当前运行环境以确保文档转换流程顺畅",
            button_text="执行环境检查",
            parent=self,
        )
        self._header.action_button.setObjectName("run_check_button")
        self._header.action_button.clicked.connect(self._run_check)

        cards_layout = QGridLayout()
        cards_layout.setContentsMargins(0, 0, 0, 0)
        cards_layout.setHorizontalSpacing(14)
        cards_layout.setVerticalSpacing(14)
        initial_view = self._check_service.get_initial_view_model()
        for index, item in enumerate(initial_view.items):
            card = StatusCard(
                title=item.title,
                status=item.status,
                detail=item.detail,
                parent=self,
            )
            self._cards[item.key] = card
            cards_layout.addWidget(card, 0, index)

        self._diagnostic_text = QPlainTextEdit(self)
        self._diagnostic_text.setObjectName("diagnostic_text")
        self._diagnostic_text.setReadOnly(True)
        self._diagnostic_text.setPlaceholderText("诊断详情将在检查后显示。")

        self._log_text = QPlainTextEdit(self)
        self._log_text.setObjectName("check_log_text")
        self._log_text.setReadOnly(True)
        self._log_text.setPlaceholderText("系统日志输出。")

        diagnostic_panel = self._build_panel("诊断详情", self._diagnostic_text)
        log_panel = self._build_panel("系统日志", self._log_text, dark=True)

        lower_layout = QHBoxLayout()
        lower_layout.setContentsMargins(0, 0, 0, 0)
        lower_layout.setSpacing(18)
        lower_layout.addWidget(diagnostic_panel, 1)
        lower_layout.addWidget(log_panel, 1)

        self._last_check_label = QLabel("最后检查时间：尚未执行", self)
        self._last_check_label.setObjectName("mutedText")
        footer_panel = QFrame(self)
        footer_panel.setObjectName("pageCard")
        footer_layout = QHBoxLayout(footer_panel)
        footer_layout.setContentsMargins(18, 18, 18, 18)
        footer_layout.addWidget(QLabel("环境检查结果已准备就绪", footer_panel))
        footer_layout.addStretch(1)
        footer_layout.addWidget(self._last_check_label)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 18, 24, 24)
        layout.setSpacing(18)
        layout.addWidget(self._header)
        layout.addLayout(cards_layout)
        layout.addLayout(lower_layout)
        layout.addWidget(footer_panel)
        layout.addStretch(1)

    def _run_check(self) -> None:
        self._log_text.clear()
        result = self._check_service.run_check()
        for item in result.items:
            card = self._cards.get(item.key)
            if card is None:
                continue
            card.update_content(status=item.status, detail=item.detail)

        self._diagnostic_text.setPlainText(result.diagnostics)
        for line in result.logs:
            self._log_text.appendPlainText(line)
        self._last_check_label.setText(
            f"最后检查时间：{QDateTime.currentDateTime().toString('yyyy-MM-dd HH:mm:ss')}"
        )

    def find_log_text(self) -> QPlainTextEdit:
        return self._log_text

    def _build_panel(
        self,
        title: str,
        content: QWidget,
        dark: bool = False,
    ) -> QFrame:
        panel = QFrame(self)
        panel.setObjectName("logCard" if dark else "pageCard")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)
        title_label = QLabel(title, panel)
        title_label.setObjectName("sectionTitle")
        layout.addWidget(title_label)
        layout.addWidget(content)
        return panel
