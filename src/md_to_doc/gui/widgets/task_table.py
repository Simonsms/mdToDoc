from PySide6.QtCore import Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QAbstractItemView,
    QHeaderView,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from ..services.conversion_service import FileStatusUpdate


class TaskTable(QWidget):
    STATUS_TEXT = {
        "pending": "排队中",
        "running": "转换中",
        "success": "成功",
        "failed": "失败",
        "cancelled": "已取消",
    }

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("taskTablePanel")
        self._table = QTableWidget(0, 3, self)
        self._table.setObjectName("taskTable")
        self._table.setHorizontalHeaderLabels(["文件名", "当前状态", "说明"])
        self._table.setCornerButtonEnabled(False)
        self._table.setShowGrid(False)
        self._table.setAlternatingRowColors(True)
        self._table.setWordWrap(False)
        self._table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self._table.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self._table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self._table.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self._table.verticalHeader().hide()
        self._table.verticalHeader().setDefaultSectionSize(38)
        header = self._table.horizontalHeader()
        header.setStretchLastSection(True)
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self._row_by_file_name: dict[str, int] = {}

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self._table)

    def append_update(self, update: FileStatusUpdate) -> None:
        row = self._row_by_file_name.get(update.file_name)
        if row is None:
            row = self._table.rowCount()
            self._table.insertRow(row)
            self._row_by_file_name[update.file_name] = row
            file_item = QTableWidgetItem(update.file_name)
            file_item.setTextAlignment(
                Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
            )
            self._table.setItem(row, 0, file_item)

        status_item = QTableWidgetItem(self._display_status(update.status))
        status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        self._apply_status_colors(status_item, update.status)
        self._table.setItem(row, 1, status_item)

        message_item = QTableWidgetItem(update.message)
        message_item.setTextAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )
        self._table.setItem(row, 2, message_item)

    def row_count(self) -> int:
        return self._table.rowCount()

    def cell_text(self, row: int, column: int) -> str:
        item = self._table.item(row, column)
        return "" if item is None else item.text()

    def clear_rows(self) -> None:
        self._table.setRowCount(0)
        self._row_by_file_name.clear()

    def set_pending_files(self, file_names: list[str]) -> None:
        self.clear_rows()
        for file_name in file_names:
            self.append_update(
                FileStatusUpdate(
                    file_name=file_name,
                    status="pending",
                    message="等待处理",
                )
            )

    @classmethod
    def _display_status(cls, status: str) -> str:
        return cls.STATUS_TEXT.get(status, status)

    @staticmethod
    def _apply_status_colors(item: QTableWidgetItem, status: str) -> None:
        if status == "success":
            item.setForeground(QColor("#1f9a63"))
            return
        if status == "failed":
            item.setForeground(QColor("#d44f4a"))
            return
        if status == "running":
            item.setForeground(QColor("#2557d6"))
            return
        item.setForeground(QColor("#6f7f95"))
