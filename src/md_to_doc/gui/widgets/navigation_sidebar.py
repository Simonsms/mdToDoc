from PySide6.QtCore import Qt
from PySide6.QtWidgets import QListWidget, QListWidgetItem


class NavigationSidebar(QListWidget):
    ITEMS = (
        ("env_check", "环境检查"),
        ("workspace", "转换工作台"),
        ("batch_progress", "批量进度"),
        ("history", "历史记录"),
        ("settings", "设置"),
        ("help", "帮助"),
    )

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        for key, label in self.ITEMS:
            item = QListWidgetItem(label)
            item.setData(Qt.ItemDataRole.UserRole, key)
            self.addItem(item)
        if self.count() > 0:
            self.setCurrentRow(0)

    def items(self) -> list[tuple[str, str]]:
        runtime_items: list[tuple[str, str]] = []
        for index in range(self.count()):
            item = self.item(index)
            key = item.data(Qt.ItemDataRole.UserRole)
            runtime_items.append(("" if key is None else str(key), item.text()))
        return runtime_items

    def labels(self) -> list[str]:
        return [self.item(index).text() for index in range(self.count())]

    def current_key(self) -> str:
        current_item = self.currentItem()
        if current_item is None:
            return ""
        key = current_item.data(Qt.ItemDataRole.UserRole)
        return "" if key is None else str(key)

    def current_label(self) -> str:
        current_item = self.currentItem()
        return "" if current_item is None else current_item.text()
