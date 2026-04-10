from PySide6.QtWidgets import QListWidget


class NavigationSidebar(QListWidget):
    ITEMS = ["环境检查", "转换工作台", "批量进度", "历史记录", "设置", "帮助"]

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.addItems(self.ITEMS)
        if self.count() > 0:
            self.setCurrentRow(0)
