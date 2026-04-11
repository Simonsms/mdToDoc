from pathlib import Path
from datetime import datetime

from PySide6.QtCore import Qt
from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from src.md_to_doc.scanner import scan_inputs

from .app_state import AppState
from .pages.environment_page import EnvironmentPage
from .models import GuiSettings, HistoryRecord
from .pages.help_page import HelpPage
from .pages.history_page import HistoryPage
from .pages.progress_page import ProgressPage
from .pages.settings_page import SettingsPage
from .pages.workspace_page import WorkspacePage
from .services.conversion_service import ConversionRunResult, ConversionService
from .services.history_store import HistoryStore
from .services.path_actions import PathActions
from .services.settings_store import SettingsStore
from .widgets.navigation_sidebar import NavigationSidebar
from .widgets.status_bar import AppStatusBar


class MainWindow(QMainWindow):
    PAGE_TRAILS = {
        "env_check": "当前位置：工作台 / 环境检查",
        "workspace": "当前位置：工作台 / 转换核心",
        "batch_progress": "当前位置：工作台 / 批量进度",
        "history": "当前位置：记录 / 历史记录",
        "settings": "当前位置：系统 / 设置",
        "help": "当前位置：帮助 / 使用说明",
    }

    def __init__(
        self,
        conversion_service: ConversionService | None = None,
        path_actions: PathActions | None = None,
        settings_store: SettingsStore | None = None,
        history_store: HistoryStore | None = None,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Markdown 转 Word 工具")
        self.resize(1366, 860)
        self.setMinimumSize(1180, 760)
        self._app_state = AppState()
        self._conversion_service = conversion_service or ConversionService()
        self._path_actions = path_actions or PathActions()
        self._settings_store = settings_store or SettingsStore()
        self._history_store = history_store or HistoryStore()
        self._navigation = NavigationSidebar()
        self._content_stack = QStackedWidget(self)
        self._content_stack.setObjectName("contentStack")
        self._status_bar = AppStatusBar(self)
        self._top_title_label = QLabel("Markdown 文档架构师", self)
        self._top_title_label.setObjectName("windowTitleLabel")
        self._top_breadcrumb_label = QLabel("", self)
        self._top_breadcrumb_label.setObjectName("windowBreadcrumb")
        self._pages = {
            "env_check": EnvironmentPage(parent=self),
            "workspace": WorkspacePage(parent=self),
            "batch_progress": ProgressPage(
                on_open_output_dir=self._open_output_directory,
                on_retry_failed=self._retry_last_request,
                on_cancel=self._cancel_current_task,
                parent=self,
            ),
            "history": HistoryPage(parent=self),
            "settings": SettingsPage(parent=self),
            "help": HelpPage(parent=self),
        }

        for page in self._pages.values():
            self._content_stack.addWidget(page)

        self._navigation.currentRowChanged.connect(self._sync_current_page)
        self._pages["workspace"].conversion_requested.connect(
            self._handle_workspace_request
        )
        self._pages["history"].open_output_requested.connect(
            self._open_history_output_directory
        )
        self._pages["history"].restore_requested.connect(self._restore_history_record)
        self._pages["settings"].settings_saved.connect(self._save_settings)

        shell = QWidget(self)
        shell.setObjectName("appShell")
        layout = QHBoxLayout(shell)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addWidget(self._navigation)

        content_shell = QWidget(shell)
        content_shell.setObjectName("mainSurface")
        content_layout = QVBoxLayout(content_shell)
        content_layout.setContentsMargins(16, 10, 16, 0)
        content_layout.setSpacing(10)

        top_bar = QWidget(content_shell)
        top_bar.setObjectName("windowTopBar")
        top_bar_layout = QHBoxLayout(top_bar)
        top_bar_layout.setContentsMargins(12, 8, 12, 8)
        top_bar_layout.setSpacing(12)
        top_bar_layout.addWidget(self._top_title_label)
        top_bar_layout.addWidget(self._top_breadcrumb_label, 1)

        content_layout.addWidget(top_bar)
        content_layout.addWidget(self._content_stack, 1)
        layout.addWidget(content_shell, stretch=1)

        self.setCentralWidget(shell)
        self.setStatusBar(self._status_bar)
        self._load_initial_state()
        self._sync_current_page(self._navigation.currentRow())

    def _sync_current_page(self, row: int) -> None:
        if row < 0 or row >= self._navigation.count():
            return

        page_key = self._navigation.item(row).data(Qt.ItemDataRole.UserRole)
        if page_key is None:
            return

        page = self._pages.get(str(page_key))
        if page is None:
            return

        self._content_stack.setCurrentWidget(page)
        self._top_breadcrumb_label.setText(
            self.PAGE_TRAILS.get(str(page_key), f"当前位置：{self.current_page_name()}")
        )

    def _handle_workspace_request(self, request) -> None:
        self._app_state.current_request = request
        self._status_bar.show_workspace_request_created(request.mode)
        self.show_progress_page()
        self._pages["batch_progress"].begin_task(
            Path(request.source_path).name,
            self._planned_file_names(request),
        )
        self._run_conversion(request)

    def _run_conversion(self, request) -> None:
        progress_page = self._pages["batch_progress"]
        self._conversion_service.start(
            request,
            on_log=progress_page.append_log,
            on_update=progress_page.append_update,
            on_finished=self._handle_conversion_finished,
        )

    def show_progress_page(self) -> None:
        self._navigation.setCurrentRow(2)

    def current_page_name(self) -> str:
        current_widget = self._content_stack.currentWidget()
        for key, page in self._pages.items():
            if page is current_widget:
                for item_key, label in self._navigation.items():
                    if item_key == key:
                        return label
        return ""

    def _retry_last_request(self) -> None:
        request = self._app_state.current_request
        if request is None:
            self._status_bar.showMessage("没有可重试的转换请求")
            return
        self._status_bar.showMessage("正在重试上一次转换请求")
        self._run_conversion(request)

    def _open_output_directory(self) -> None:
        request = self._app_state.current_request
        if request is None:
            self._status_bar.showMessage("当前没有可打开的输出目录")
            return
        self._path_actions.open_directory(request.output_path)
        self._status_bar.showMessage("已打开输出目录")

    def _cancel_current_task(self) -> None:
        if self._conversion_service.cancel():
            self._status_bar.showMessage("已发送取消任务请求")
            return
        self._status_bar.showMessage("当前没有运行中的转换任务")

    def _handle_conversion_finished(self, result: ConversionRunResult) -> None:
        self._app_state.logs = result.logs
        self._append_history_record(result)
        if result.exit_code == 0:
            self._status_bar.showMessage("转换任务已完成")
            return
        self._status_bar.showMessage("转换任务已结束，但存在失败项")

    def closeEvent(self, event: QCloseEvent) -> None:
        self._conversion_service.cancel()
        super().closeEvent(event)

    def _planned_file_names(self, request) -> list[str]:
        tasks = scan_inputs(
            Path(request.source_path),
            recursive=request.recursive,
        )
        return [task.source_path.name for task in tasks]

    def _load_initial_state(self) -> None:
        self._app_state.settings = self._settings_store.load()
        self._app_state.history_records = self._history_store.load()
        self._pages["workspace"].apply_settings(self._app_state.settings)
        self._pages["settings"].set_settings(self._app_state.settings)
        self._pages["history"].set_records(self._app_state.history_records)

    def _save_settings(self, settings: GuiSettings) -> None:
        self._app_state.settings = self._settings_store.save(settings)
        self._pages["workspace"].apply_settings(self._app_state.settings)
        self._pages["settings"].set_settings(self._app_state.settings)
        self._status_bar.showMessage("默认设置已保存")

    def _append_history_record(self, result: ConversionRunResult) -> None:
        request = self._app_state.current_request
        if request is None:
            return

        record = HistoryRecord(
            created_at=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            status="成功" if result.exit_code == 0 else "失败",
            mode=request.mode,
            source_path=request.source_path,
            template_path=request.template_path,
            output_path=request.output_path,
            config_path=request.config_path,
            recursive=request.recursive,
            keep_intermediate=request.keep_intermediate,
            disable_word_postprocess=request.disable_word_postprocess,
        )
        self._app_state.history_records = self._history_store.append(record)
        self._pages["history"].set_records(self._app_state.history_records)

    def _open_history_output_directory(self, output_path: str) -> None:
        self._path_actions.open_directory(output_path)
        self._status_bar.showMessage("已打开历史任务输出目录")

    def _restore_history_record(self, record: HistoryRecord) -> None:
        request = record.to_request()
        self._app_state.current_request = request
        self._pages["workspace"].apply_request(request)
        self._navigation.setCurrentRow(1)
        self._status_bar.showMessage("已将历史任务参数回填到工作台")
