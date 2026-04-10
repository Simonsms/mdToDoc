from PySide6.QtWidgets import QListWidget


class NavigationSidebar(QListWidget):
    ITEMS = [
        ("env_check", "环境检查"),
        ("workspace", "转换工作台"),
        ("batch_progress", "批量进度"),
        ("history", "历史记录"),
        ("settings", "设置"),
        ("help", "帮助"),
    ]

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.addItems([label for _, label in self.ITEMS])
        if self.count() > 0:
            self.setCurrentRow(0)

    def items(self) -> list[tuple[str, str]]:
        return list(self.ITEMS)

    def labels(self) -> list[str]:
        return [label for _, label in self.ITEMS]

    def currentLabel(self) -> str:
        current_item = self.currentItem()
        return "" if current_item is None else current_item.text()
