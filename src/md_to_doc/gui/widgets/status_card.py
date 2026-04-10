from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout, QWidget


class StatusCard(QFrame):
    def __init__(
        self,
        title: str,
        status: str = "pending",
        detail: str = "",
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._title_label = QLabel(title, self)
        self._status_label = QLabel(self)
        self._detail_label = QLabel(self)
        self._detail_label.setWordWrap(True)

        layout = QVBoxLayout(self)
        layout.addWidget(self._title_label)
        layout.addWidget(self._status_label)
        layout.addWidget(self._detail_label)

        self.setFrameShape(QFrame.Shape.StyledPanel)
        self.update_content(status=status, detail=detail)

    def update_content(self, status: str, detail: str) -> None:
        self._status_label.setText(self._status_text(status))
        self._detail_label.setText(detail)

    def status_text(self) -> str:
        return self._status_label.text()

    @staticmethod
    def _status_text(status: str) -> str:
        if status == "success":
            return "状态: 成功"
        if status == "failed":
            return "状态: 失败"
        return "状态: 待检查"
