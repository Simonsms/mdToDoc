from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QAbstractItemView,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from ..models import HistoryRecord
from ..widgets.page_header import PageHeader


class HistoryPage(QWidget):
    open_output_requested = Signal(str)
    restore_requested = Signal(object)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("pageSurface")
        self._records: list[HistoryRecord] = []
        self._header = PageHeader(
            title="历史记录",
            subtitle="查看最近转换任务，并把历史参数一键回填到工作台。",
            parent=self,
        )
        self._table = QTableWidget(0, 5, self)
        self._table.setObjectName("historyTable")
        self._table.setHorizontalHeaderLabels(["时间", "模式", "输入", "输出", "结果"])
        self._table.verticalHeader().setVisible(False)
        self._table.horizontalHeader().setStretchLastSection(True)
        self._table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self._table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self._table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self._table.setAlternatingRowColors(True)
        self._table.setCornerButtonEnabled(False)
        self._table.itemSelectionChanged.connect(self._refresh_actions)

        self._open_output_button = QPushButton("打开输出目录", self)
        self._restore_button = QPushButton("重新填回工作台", self)
        self._open_output_button.setObjectName("secondaryButton")
        self._restore_button.setObjectName("primaryButton")

        actions_layout = QHBoxLayout()
        actions_layout.setContentsMargins(0, 0, 0, 0)
        actions_layout.setSpacing(10)
        actions_layout.addWidget(self._open_output_button)
        actions_layout.addWidget(self._restore_button)
        actions_layout.addStretch(1)

        card = QFrame(self)
        card.setObjectName("pageCard")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(18, 18, 18, 18)
        card_layout.setSpacing(12)
        title = QLabel("最近任务", card)
        title.setObjectName("sectionTitle")
        card_layout.addWidget(title)
        card_layout.addLayout(actions_layout)
        card_layout.addWidget(self._table)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 18, 24, 24)
        layout.setSpacing(18)
        layout.addWidget(self._header)
        layout.addWidget(card, 1)

        self._open_output_button.clicked.connect(self._emit_open_output)
        self._restore_button.clicked.connect(self._emit_restore)
        self._refresh_actions()

    def set_records(self, records: list[HistoryRecord]) -> None:
        self._records = list(records)
        self._table.setRowCount(len(records))

        for row, record in enumerate(records):
            values = (
                record.created_at,
                self._mode_label(record.mode),
                record.source_path,
                record.output_path,
                record.status,
            )
            for column, value in enumerate(values):
                item = QTableWidgetItem(value)
                item.setTextAlignment(
                    Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft
                )
                self._table.setItem(row, column, item)

        if records:
            self._table.selectRow(0)
        self._refresh_actions()

    def table(self) -> QTableWidget:
        return self._table

    def open_output_button(self) -> QPushButton:
        return self._open_output_button

    def restore_button(self) -> QPushButton:
        return self._restore_button

    def current_record(self) -> HistoryRecord | None:
        row = self._table.currentRow()
        if row < 0 or row >= len(self._records):
            return None
        return self._records[row]

    def _refresh_actions(self) -> None:
        enabled = self.current_record() is not None
        self._open_output_button.setEnabled(enabled)
        self._restore_button.setEnabled(enabled)

    def _emit_open_output(self) -> None:
        record = self.current_record()
        if record is None:
            return
        self.open_output_requested.emit(record.output_path)

    def _emit_restore(self) -> None:
        record = self.current_record()
        if record is None:
            return
        self.restore_requested.emit(record)

    def _mode_label(self, mode: str) -> str:
        if mode == "directory":
            return "批量目录"
        return "单文件"
