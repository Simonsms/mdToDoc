from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget


class StatusCard(QFrame):
    def __init__(
        self,
        title: str,
        status: str = "pending",
        detail: str = "",
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("statusCard")
        self._title_label = QLabel(title, self)
        self._title_label.setObjectName("statusCardTitle")
        self._status_label = QLabel(self)
        self._status_label.setObjectName("statusCardBadge")
        self._value_label = QLabel(self)
        self._value_label.setObjectName("statusCardValue")
        self._detail_label = QLabel(self)
        self._detail_label.setObjectName("statusCardDetail")
        self._detail_label.setWordWrap(True)

        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.addWidget(self._title_label, 1)
        header_layout.addWidget(self._status_label)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(10)
        layout.addLayout(header_layout)
        layout.addWidget(self._value_label)
        layout.addWidget(self._detail_label)

        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.update_content(status=status, detail=detail)

    def update_content(self, status: str, detail: str) -> None:
        self.setProperty("status", status)
        self._status_label.setText(self._status_text(status))
        self._status_label.setProperty("status", status)
        self._value_label.setText(self._primary_value(detail))
        self._detail_label.setText(detail)
        self.style().unpolish(self)
        self.style().polish(self)
        self._status_label.style().unpolish(self._status_label)
        self._status_label.style().polish(self._status_label)

    def status_text(self) -> str:
        return self._status_label.text()

    @staticmethod
    def _status_text(status: str) -> str:
        if status == "success":
            return "运行正常"
        if status == "warning":
            return "需要警告"
        if status == "failed":
            return "未就绪组件"
        return "等待检查"

    @staticmethod
    def _primary_value(detail: str) -> str:
        if "| 版本 " in detail:
            return detail.split("| 版本 ", maxsplit=1)[1].strip()
        if "路径 " in detail:
            return detail.split("路径 ", maxsplit=1)[1].strip()
        if "FAILED - " in detail:
            return detail.split("FAILED - ", maxsplit=1)[1].strip()
        if "OK - " in detail:
            return detail.split("OK - ", maxsplit=1)[1].strip()
        return detail.strip() or "-"
