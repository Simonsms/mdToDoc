import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication, QLabel, QPushButton

import src.md_to_doc.gui.app as app_module
from src.md_to_doc.gui.app import build_application
from src.md_to_doc.gui.main_window import MainWindow
from src.md_to_doc.gui.models import GuiSettings, HistoryRecord
from src.md_to_doc.gui.pages.environment_page import EnvironmentPage
from src.md_to_doc.gui.pages.history_page import HistoryPage
from src.md_to_doc.gui.pages.progress_page import ProgressPage
from src.md_to_doc.gui.pages.workspace_page import WorkspacePage
from src.md_to_doc.gui.services.conversion_service import ConversionRunResult, FileStatusUpdate
from src.md_to_doc.gui.services.history_store import HistoryStore
from src.md_to_doc.gui.services.settings_store import SettingsStore
from src.md_to_doc.gui.widgets.navigation_sidebar import NavigationSidebar
from src.md_to_doc.gui.widgets.status_bar import AppStatusBar


def test_build_application_returns_qapplication():
    app = build_application([])
    assert isinstance(app, QApplication)
    assert app.applicationName() == "Markdown 转 Word 工具"
    assert "QMainWindow" in app.styleSheet()


def test_build_application_reuses_existing_qapplication_instance():
    first_app = build_application([])
    second_app = build_application([])
    assert second_app is first_app


def test_build_application_reuses_pytest_qt_qapp_instance(qapp):
    qapp.setApplicationName("temporary-name")
    app = build_application([])
    assert app is qapp
    assert app.applicationName() == "Markdown 转 Word 工具"


def test_gui_app_main_builds_window_and_returns_exec_code(monkeypatch):
    events = []

    class FakeApp:
        def exec(self):
            events.append("exec")
            return 0

    class FakeWindow:
        def show(self):
            events.append("show")

    monkeypatch.setattr(app_module, "build_application", lambda argv: FakeApp())
    monkeypatch.setattr(app_module, "MainWindow", lambda: FakeWindow())

    assert app_module.main([]) == 0
    assert events == ["show", "exec"]


def test_build_application_raises_when_existing_instance_is_not_qapplication(
    monkeypatch,
):
    class FakeQApplication:
        @staticmethod
        def instance():
            return object()

    monkeypatch.setattr(app_module, "QApplication", FakeQApplication)

    with pytest.raises(
        RuntimeError, match="Existing Qt application instance is not QApplication"
    ):
        build_application([])


def test_main_window_shows_expected_navigation_items(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)

    navigation = window.findChild(NavigationSidebar)
    environment_page = window.findChild(EnvironmentPage)
    status_bar = window.statusBar()

    assert navigation is not None
    assert isinstance(navigation, NavigationSidebar)
    assert environment_page is not None
    assert isinstance(environment_page, EnvironmentPage)
    assert isinstance(status_bar, AppStatusBar)
    assert window.centralWidget() is not None

    expected_items = [
        ("env_check", "环境检查"),
        ("workspace", "转换工作台"),
        ("batch_progress", "批量进度"),
        ("history", "历史记录"),
        ("settings", "设置"),
        ("help", "帮助"),
    ]
    assert navigation.items() == expected_items
    assert navigation.labels() == [
        "环境检查",
        "转换工作台",
        "批量进度",
        "历史记录",
        "设置",
        "帮助",
    ]
    assert navigation.currentRow() == 0
    assert navigation.current_label() == "环境检查"
    assert navigation.current_key() == "env_check"

    navigation.setCurrentRow(2)
    assert navigation.current_key() == "batch_progress"
    assert navigation.current_label() == "批量进度"

    second_item = navigation.item(1)
    second_item.setText("转换工作台-临时")
    second_item.setData(Qt.ItemDataRole.UserRole, "workspace_temp")
    assert navigation.labels()[1] == "转换工作台-临时"
    assert navigation.items()[1] == ("workspace_temp", "转换工作台-临时")


def test_navigation_sidebar_renders_flat_static_buttons(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)

    navigation = window.findChild(NavigationSidebar)
    assert navigation is not None

    buttons = navigation.findChildren(QPushButton)
    assert [button.text() for button in buttons] == [
        "环境检查",
        "转换工作台",
        "批量进度",
        "历史记录",
        "设置",
        "帮助",
    ]


def test_main_window_title_uses_product_name(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)

    assert window.windowTitle() == "Markdown 转 Word 工具"


def test_navigation_sidebar_shows_release_version(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)

    navigation = window.findChild(NavigationSidebar)
    assert navigation is not None

    version_labels = [label.text() for label in navigation.findChildren(QLabel)]

    assert "V1.0.0" in version_labels


def test_main_window_updates_status_bar_when_workspace_request_is_created(
    qtbot, tmp_path
):
    source_file = tmp_path / "demo.md"
    template_file = tmp_path / "template.docx"
    output_dir = tmp_path / "out"
    source_file.write_text("# demo", encoding="utf-8")
    template_file.write_text("template", encoding="utf-8")
    output_dir.mkdir()

    history_store = HistoryStore(tmp_path / "gui-history.json")
    window = MainWindow(history_store=history_store)
    qtbot.addWidget(window)
    workspace_page = window.findChild(WorkspacePage)
    assert workspace_page is not None

    workspace_page.set_mode("single_file")
    workspace_page.set_source_path(str(source_file))
    workspace_page.set_template_path(str(template_file))
    workspace_page.set_output_path(str(output_dir))

    qtbot.mouseClick(workspace_page.start_button(), Qt.MouseButton.LeftButton)

    assert "已创建转换请求" in window.statusBar().currentMessage()


def test_main_window_switches_to_progress_after_workspace_start(qtbot, tmp_path):
    source_file = tmp_path / "demo.md"
    template_file = tmp_path / "template.docx"
    output_dir = tmp_path / "out"
    source_file.write_text("# demo", encoding="utf-8")
    template_file.write_text("template", encoding="utf-8")
    output_dir.mkdir()

    history_store = HistoryStore(tmp_path / "gui-history.json")
    window = MainWindow(history_store=history_store)
    qtbot.addWidget(window)
    workspace_page = window.findChild(WorkspacePage)
    assert workspace_page is not None

    workspace_page.set_mode("single_file")
    workspace_page.set_source_path(str(source_file))
    workspace_page.set_template_path(str(template_file))
    workspace_page.set_output_path(str(output_dir))

    qtbot.mouseClick(workspace_page.start_button(), Qt.MouseButton.LeftButton)

    assert window.current_page_name() == "批量进度"


class FakeConversionService:
    def __init__(self) -> None:
        self.requests = []
        self.cancel_called = False

    def start(self, request, on_log, on_update, on_finished):
        self.requests.append(request)
        result = ConversionRunResult(
            exit_code=0,
            updates=[
                FileStatusUpdate(
                    file_name="demo.md",
                    status="success",
                    message="E:\\out\\demo.docx",
                )
            ],
            logs=[],
            raw_lines=["demo.md | convert | ok | E:\\out\\demo.docx"],
        )
        for line in result.raw_lines:
            on_log(line)
        for update in result.updates:
            on_update(update)
        on_finished(result)

    def cancel(self):
        self.cancel_called = True
        return True


class FakePathActions:
    def __init__(self) -> None:
        self.opened_paths = []

    def open_directory(self, path: str) -> None:
        self.opened_paths.append(path)


class FakeIdleConversionService:
    def __init__(self) -> None:
        self.requests = []
        self.cancel_called = False

    def start(self, request, on_log, on_update, on_finished):
        self.requests.append(request)

    def cancel(self):
        self.cancel_called = True
        return True


def test_main_window_prefills_pending_files_for_directory_task(qtbot, tmp_path):
    source_dir = tmp_path / "docs"
    template_file = tmp_path / "template.docx"
    output_dir = tmp_path / "out"
    source_dir.mkdir()
    (source_dir / "a.md").write_text("# a", encoding="utf-8")
    (source_dir / "b.md").write_text("# b", encoding="utf-8")
    template_file.write_text("template", encoding="utf-8")
    output_dir.mkdir()

    conversion_service = FakeIdleConversionService()
    history_store = HistoryStore(tmp_path / "gui-history.json")
    window = MainWindow(
        conversion_service=conversion_service,
        history_store=history_store,
    )
    qtbot.addWidget(window)
    workspace_page = window.findChild(WorkspacePage)
    progress_page = window.findChild(ProgressPage)
    assert workspace_page is not None
    assert progress_page is not None

    workspace_page.set_mode("directory")
    workspace_page.set_source_path(str(source_dir))
    workspace_page.set_template_path(str(template_file))
    workspace_page.set_output_path(str(output_dir))

    qtbot.mouseClick(workspace_page.start_button(), Qt.MouseButton.LeftButton)

    assert progress_page.progress_text() == "完成 0 / 2"
    assert progress_page.table_row_count() == 2


def test_main_window_writes_conversion_logs_into_progress_page(qtbot, tmp_path):
    source_file = tmp_path / "demo.md"
    template_file = tmp_path / "template.docx"
    output_dir = tmp_path / "out"
    source_file.write_text("# demo", encoding="utf-8")
    template_file.write_text("template", encoding="utf-8")
    output_dir.mkdir()

    conversion_service = FakeConversionService()
    history_store = HistoryStore(tmp_path / "gui-history.json")
    window = MainWindow(
        conversion_service=conversion_service,
        history_store=history_store,
    )
    qtbot.addWidget(window)
    workspace_page = window.findChild(WorkspacePage)
    progress_page = window.findChild(ProgressPage)
    assert workspace_page is not None
    assert progress_page is not None

    workspace_page.set_mode("single_file")
    workspace_page.set_source_path(str(source_file))
    workspace_page.set_template_path(str(template_file))
    workspace_page.set_output_path(str(output_dir))

    qtbot.mouseClick(workspace_page.start_button(), Qt.MouseButton.LeftButton)

    assert len(conversion_service.requests) == 1
    assert "demo.md | convert | ok | E:\\out\\demo.docx" in progress_page.log_text()
    assert progress_page.task_name_text() == f"当前任务：{source_file.name}"


def test_main_window_retries_last_request_from_progress_page(qtbot, tmp_path):
    source_file = tmp_path / "demo.md"
    template_file = tmp_path / "template.docx"
    output_dir = tmp_path / "out"
    source_file.write_text("# demo", encoding="utf-8")
    template_file.write_text("template", encoding="utf-8")
    output_dir.mkdir()

    conversion_service = FakeConversionService()
    history_store = HistoryStore(tmp_path / "gui-history.json")
    window = MainWindow(
        conversion_service=conversion_service,
        history_store=history_store,
    )
    qtbot.addWidget(window)
    workspace_page = window.findChild(WorkspacePage)
    progress_page = window.findChild(ProgressPage)
    assert workspace_page is not None
    assert progress_page is not None

    workspace_page.set_mode("single_file")
    workspace_page.set_source_path(str(source_file))
    workspace_page.set_template_path(str(template_file))
    workspace_page.set_output_path(str(output_dir))

    qtbot.mouseClick(workspace_page.start_button(), Qt.MouseButton.LeftButton)
    progress_page.retry_failed_button.click()

    assert len(conversion_service.requests) == 2


def test_main_window_opens_output_directory_from_progress_page(qtbot, tmp_path):
    source_file = tmp_path / "demo.md"
    template_file = tmp_path / "template.docx"
    output_dir = tmp_path / "out"
    source_file.write_text("# demo", encoding="utf-8")
    template_file.write_text("template", encoding="utf-8")
    output_dir.mkdir()

    conversion_service = FakeConversionService()
    path_actions = FakePathActions()
    history_store = HistoryStore(tmp_path / "gui-history.json")
    window = MainWindow(
        conversion_service=conversion_service,
        path_actions=path_actions,
        history_store=history_store,
    )
    qtbot.addWidget(window)
    workspace_page = window.findChild(WorkspacePage)
    progress_page = window.findChild(ProgressPage)
    assert workspace_page is not None
    assert progress_page is not None

    workspace_page.set_mode("single_file")
    workspace_page.set_source_path(str(source_file))
    workspace_page.set_template_path(str(template_file))
    workspace_page.set_output_path(str(output_dir))

    qtbot.mouseClick(workspace_page.start_button(), Qt.MouseButton.LeftButton)
    progress_page.open_output_button.click()

    assert path_actions.opened_paths == [str(output_dir)]


def test_main_window_cancels_current_task_from_progress_page(qtbot, tmp_path):
    source_file = tmp_path / "demo.md"
    template_file = tmp_path / "template.docx"
    output_dir = tmp_path / "out"
    source_file.write_text("# demo", encoding="utf-8")
    template_file.write_text("template", encoding="utf-8")
    output_dir.mkdir()

    conversion_service = FakeConversionService()
    history_store = HistoryStore(tmp_path / "gui-history.json")
    window = MainWindow(
        conversion_service=conversion_service,
        history_store=history_store,
    )
    qtbot.addWidget(window)
    workspace_page = window.findChild(WorkspacePage)
    progress_page = window.findChild(ProgressPage)
    assert workspace_page is not None
    assert progress_page is not None

    workspace_page.set_mode("single_file")
    workspace_page.set_source_path(str(source_file))
    workspace_page.set_template_path(str(template_file))
    workspace_page.set_output_path(str(output_dir))

    qtbot.mouseClick(workspace_page.start_button(), Qt.MouseButton.LeftButton)
    progress_page.cancel_button.click()

    assert conversion_service.cancel_called is True


def test_main_window_loads_saved_settings_into_workspace(qtbot, tmp_path):
    template_file = tmp_path / "template.docx"
    output_dir = tmp_path / "output"
    config_file = tmp_path / "mapping.yaml"
    template_file.write_text("template", encoding="utf-8")
    output_dir.mkdir()
    config_file.write_text("name: demo", encoding="utf-8")

    settings_store = SettingsStore(tmp_path / "gui-settings.json")
    settings_store.save(
        GuiSettings(
            template_path=str(template_file),
            output_path=str(output_dir),
            config_path=str(config_file),
            recursive=True,
            keep_intermediate=True,
            disable_word_postprocess=True,
        )
    )

    window = MainWindow(settings_store=settings_store)
    qtbot.addWidget(window)
    workspace_page = window.findChild(WorkspacePage)
    assert workspace_page is not None

    workspace_page.set_mode("directory")

    assert workspace_page.template_path() == str(template_file)
    assert workspace_page.output_path() == str(output_dir)
    assert workspace_page.config_path() == str(config_file)
    assert workspace_page.option_panel().recursive_checkbox.isChecked() is True
    assert workspace_page.option_panel().keep_intermediate_checkbox.isChecked() is True
    assert (
        workspace_page.option_panel().disable_word_postprocess_checkbox.isChecked()
        is True
    )


def test_main_window_persists_finished_run_into_history(qtbot, tmp_path):
    source_file = tmp_path / "demo.md"
    template_file = tmp_path / "template.docx"
    output_dir = tmp_path / "out"
    source_file.write_text("# demo", encoding="utf-8")
    template_file.write_text("template", encoding="utf-8")
    output_dir.mkdir()

    history_store = HistoryStore(tmp_path / "gui-history.json")
    conversion_service = FakeConversionService()
    window = MainWindow(
        conversion_service=conversion_service,
        history_store=history_store,
    )
    qtbot.addWidget(window)
    workspace_page = window.findChild(WorkspacePage)
    history_page = window.findChild(HistoryPage)
    assert workspace_page is not None
    assert history_page is not None

    workspace_page.set_mode("single_file")
    workspace_page.set_source_path(str(source_file))
    workspace_page.set_template_path(str(template_file))
    workspace_page.set_output_path(str(output_dir))

    qtbot.mouseClick(workspace_page.start_button(), Qt.MouseButton.LeftButton)

    records = history_store.load()
    assert len(records) == 1
    assert records[0].source_path == str(source_file)
    assert records[0].output_path == str(output_dir)
    assert records[0].status == "成功"
    assert history_page.table().rowCount() == 1


def test_main_window_restores_history_record_into_workspace(qtbot, tmp_path):
    template_file = tmp_path / "template.docx"
    output_dir = tmp_path / "output"
    config_file = tmp_path / "mapping.yaml"
    template_file.write_text("template", encoding="utf-8")
    output_dir.mkdir()
    config_file.write_text("name: demo", encoding="utf-8")

    history_store = HistoryStore(tmp_path / "gui-history.json")
    history_store.append(
        HistoryRecord(
            created_at="2026-04-10 23:10:00",
            status="成功",
            mode="directory",
            source_path=str(tmp_path / "docs"),
            template_path=str(template_file),
            output_path=str(output_dir),
            config_path=str(config_file),
            recursive=True,
            keep_intermediate=True,
            disable_word_postprocess=False,
        )
    )

    window = MainWindow(history_store=history_store)
    qtbot.addWidget(window)
    history_page = window.findChild(HistoryPage)
    workspace_page = window.findChild(WorkspacePage)
    navigation = window.findChild(NavigationSidebar)
    assert history_page is not None
    assert workspace_page is not None
    assert navigation is not None

    navigation.setCurrentRow(3)
    history_page.table().selectRow(0)
    qtbot.mouseClick(history_page.restore_button(), Qt.MouseButton.LeftButton)

    assert navigation.current_key() == "workspace"
    assert workspace_page.source_path() == str(tmp_path / "docs")
    assert workspace_page.template_path() == str(template_file)
    assert workspace_page.output_path() == str(output_dir)
    assert workspace_page.config_path() == str(config_file)
