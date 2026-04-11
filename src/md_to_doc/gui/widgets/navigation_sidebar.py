from dataclasses import dataclass

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QPushButton, QVBoxLayout, QWidget, QLabel

from src.md_to_doc.version import APP_VERSION


@dataclass(slots=True)
class _NavigationEntry:
    key: str
    button: QPushButton

    def data(self, role: Qt.ItemDataRole):
        if role == Qt.ItemDataRole.UserRole:
            return self.key
        return None

    def setData(self, role: Qt.ItemDataRole, value) -> None:
        if role == Qt.ItemDataRole.UserRole:
            self.key = "" if value is None else str(value)

    def text(self) -> str:
        return self.button.text()

    def setText(self, value: str) -> None:
        self.button.setText(value)


class NavigationSidebar(QWidget):
    currentRowChanged = Signal(int)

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
        self.setObjectName("sidebarShell")
        self._current_row = -1
        self._entries: list[_NavigationEntry] = []

        brand_title = QLabel("架构师", self)
        brand_title.setObjectName("brandTitle")
        brand_version = QLabel(f"V{APP_VERSION}", self)
        brand_version.setObjectName("brandVersion")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(14)
        layout.addWidget(brand_title)
        layout.addWidget(brand_version)
        layout.addSpacing(22)

        for index, (key, label) in enumerate(self.ITEMS):
            button = QPushButton(label, self)
            button.setObjectName("navButton")
            button.setCheckable(True)
            button.clicked.connect(lambda _checked=False, row=index: self.setCurrentRow(row))
            self._entries.append(_NavigationEntry(key=key, button=button))
            layout.addWidget(button)

        layout.addStretch(1)

        if self.count() > 0:
            self.setCurrentRow(0)

    def count(self) -> int:
        return len(self._entries)

    def item(self, index: int) -> _NavigationEntry:
        return self._entries[index]

    def setCurrentRow(self, index: int) -> None:
        if index < 0 or index >= self.count():
            return
        if self._current_row == index:
            return

        self._current_row = index
        for row, entry in enumerate(self._entries):
            entry.button.setChecked(row == index)
        self.currentRowChanged.emit(index)

    def currentRow(self) -> int:
        return self._current_row

    def items(self) -> list[tuple[str, str]]:
        return [(entry.key, entry.text()) for entry in self._entries]

    def labels(self) -> list[str]:
        return [entry.text() for entry in self._entries]

    def current_key(self) -> str:
        if self._current_row < 0:
            return ""
        return self._entries[self._current_row].key

    def current_label(self) -> str:
        if self._current_row < 0:
            return ""
        return self._entries[self._current_row].text()
