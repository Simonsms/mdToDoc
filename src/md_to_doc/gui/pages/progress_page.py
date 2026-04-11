from collections import Counter

from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget

from ..services.conversion_service import FileStatusUpdate
from ..widgets.log_viewer import LogViewer
from ..widgets.page_header import PageHeader
from ..widgets.task_summary_panel import TaskSummaryPanel
from ..widgets.task_table import TaskTable


class ProgressPage(QWidget):
    def __init__(
        self,
        on_open_output_dir=None,
        on_retry_failed=None,
        on_cancel=None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("pageSurface")
        self._file_statuses: dict[str, FileStatusUpdate] = {}
        self._header = PageHeader(
            title="批量进度",
            subtitle="查看批量转换状态、阶段日志和最终结果收口。",
            parent=self,
        )
        self._summary_panel = TaskSummaryPanel(self)
        self._task_table = TaskTable(self)
        self._log_viewer = LogViewer(self)
        self.open_output_button = QPushButton("打开输出目录", self)
        self.retry_failed_button = QPushButton("重试失败项", self)
        self.cancel_button = QPushButton("取消任务", self)
        self.open_output_button.setObjectName("secondaryButton")
        self.retry_failed_button.setObjectName("secondaryButton")
        self.cancel_button.setObjectName("dangerButton")

        actions_layout = QHBoxLayout()
        actions_layout.setContentsMargins(0, 0, 0, 0)
        actions_layout.setSpacing(10)
        actions_layout.addWidget(self.open_output_button)
        actions_layout.addWidget(self.retry_failed_button)
        actions_layout.addWidget(self.cancel_button)
        actions_layout.addStretch(1)

        summary_card = QFrame(self)
        summary_card.setObjectName("pageCard")
        summary_layout = QVBoxLayout(summary_card)
        summary_layout.setContentsMargins(18, 18, 18, 18)
        summary_layout.setSpacing(14)
        summary_layout.addWidget(self._summary_panel)
        summary_layout.addLayout(actions_layout)

        table_card = QFrame(self)
        table_card.setObjectName("pageCard")
        table_layout = QVBoxLayout(table_card)
        table_layout.setContentsMargins(18, 18, 18, 18)
        table_layout.setSpacing(12)
        table_title = QLabel("文件队列", table_card)
        table_title.setObjectName("sectionTitle")
        table_layout.addWidget(table_title)
        table_layout.addWidget(self._task_table)

        log_card = QFrame(self)
        log_card.setObjectName("logCard")
        log_layout = QVBoxLayout(log_card)
        log_layout.setContentsMargins(18, 14, 18, 14)
        log_layout.setSpacing(10)
        log_title = QLabel("实时转换日志", log_card)
        log_title.setObjectName("logSectionTitle")
        log_layout.addWidget(log_title)
        log_layout.addWidget(self._log_viewer)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 18, 24, 24)
        layout.setSpacing(18)
        layout.addWidget(self._header)
        layout.addWidget(summary_card)
        layout.addWidget(table_card, 1)
        layout.addWidget(log_card)

        if on_open_output_dir is not None:
            self.open_output_button.clicked.connect(on_open_output_dir)
        if on_retry_failed is not None:
            self.retry_failed_button.clicked.connect(on_retry_failed)
        if on_cancel is not None:
            self.cancel_button.clicked.connect(on_cancel)

    def append_log(self, message: str) -> None:
        self._log_viewer.append_log(message)

    def begin_task(self, task_name: str, planned_files: list[str] | None = None) -> None:
        self._file_statuses.clear()
        self._log_viewer.clear()
        self._task_table.clear_rows()
        planned = [] if planned_files is None else planned_files
        for file_name in planned:
            self._file_statuses[file_name] = FileStatusUpdate(
                file_name=file_name,
                status="pending",
                message="等待处理",
            )
        if planned:
            self._task_table.set_pending_files(planned)
        self._summary_panel.set_task_name(task_name)
        self._refresh_summary()

    def append_update(self, update: FileStatusUpdate) -> None:
        self._file_statuses[update.file_name] = update
        self._task_table.append_update(update)
        self._refresh_summary()

    def log_text(self) -> str:
        return self._log_viewer.toPlainText()

    def task_name_text(self) -> str:
        return self._summary_panel.task_name_text()

    def progress_text(self) -> str:
        return self._summary_panel.progress_text()

    def progress_value(self) -> int:
        return self._summary_panel.progress_value()

    def status_text(self) -> str:
        return self._summary_panel.status_text()

    def table_row_count(self) -> int:
        return self._task_table.row_count()

    def table_cell_text(self, row: int, column: int) -> str:
        return self._task_table.cell_text(row, column)

    def _refresh_summary(self) -> None:
        counts = Counter(update.status for update in self._file_statuses.values())
        success = counts.get("success", 0)
        failed = counts.get("failed", 0)
        running = counts.get("running", 0)
        pending = counts.get("pending", 0)
        total = len(self._file_statuses)
        completed = success + failed
        self._summary_panel.set_progress(completed, total)
        self._summary_panel.set_status_counts(success, failed, running, pending)
