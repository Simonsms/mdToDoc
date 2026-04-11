from PySide6.QtWidgets import QLabel, QStatusBar


class AppStatusBar(QStatusBar):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("appStatusBar")
        self._health_label = QLabel("READY TO ARCHITECT", self)
        self._health_label.setObjectName("statusBarHealth")
        self.addPermanentWidget(self._health_label)
        self.show_ready()

    def show_ready(self) -> None:
        self.showMessage("就绪")

    def show_workspace_request_created(self, mode: str) -> None:
        mode_label = "单文件" if mode == "single_file" else "目录"
        self.showMessage(f"已创建转换请求：{mode_label}模式")
