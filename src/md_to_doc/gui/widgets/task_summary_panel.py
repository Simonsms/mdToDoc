from PySide6.QtWidgets import QLabel, QProgressBar, QVBoxLayout, QWidget


class TaskSummaryPanel(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("taskSummaryPanel")
        self._section_label = QLabel("当前批次任务", self)
        self._section_label.setObjectName("sectionEyebrow")
        self._task_name_label = QLabel("当前任务：未开始", self)
        self._task_name_label.setObjectName("summaryTaskName")
        self._progress_label = QLabel("完成 0 / 0", self)
        self._progress_label.setObjectName("summaryProgress")
        self._progress_bar = QProgressBar(self)
        self._status_label = QLabel("成功 0 | 失败 0 | 运行中 0 | 排队中 0", self)
        self._status_label.setObjectName("summaryStatus")
        self._progress_bar.setRange(0, 100)
        self._progress_bar.setValue(0)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(10)
        layout.addWidget(self._section_label)
        layout.addWidget(self._task_name_label)
        layout.addWidget(self._progress_label)
        layout.addWidget(self._progress_bar)
        layout.addWidget(self._status_label)

    def set_task_name(self, value: str) -> None:
        self._task_name_label.setText(f"当前任务：{value}")

    def set_progress(self, completed: int, total: int) -> None:
        self._progress_label.setText(f"完成 {completed} / {total}")
        value = 0 if total == 0 else int((completed / total) * 100)
        self._progress_bar.setValue(value)

    def set_status_counts(
        self, success: int, failed: int, running: int, pending: int
    ) -> None:
        self._status_label.setText(
            f"成功 {success} | 失败 {failed} | 运行中 {running} | 排队中 {pending}"
        )

    def task_name_text(self) -> str:
        return self._task_name_label.text()

    def progress_text(self) -> str:
        return self._progress_label.text()

    def progress_value(self) -> int:
        return self._progress_bar.value()

    def status_text(self) -> str:
        return self._status_label.text()
