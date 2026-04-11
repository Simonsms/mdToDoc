from PySide6.QtWidgets import QPlainTextEdit


class LogViewer(QPlainTextEdit):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("logViewer")
        self.setReadOnly(True)
        self.setPlaceholderText("转换日志将在这里实时显示。")

    def append_log(self, message: str) -> None:
        self.appendPlainText(message)
