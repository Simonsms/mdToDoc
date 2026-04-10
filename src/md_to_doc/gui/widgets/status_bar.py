from PySide6.QtWidgets import QStatusBar


class AppStatusBar(QStatusBar):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.showMessage("就绪")
