import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

import src.md_to_doc.gui.app as app_module
from src.md_to_doc.gui.app import build_application
from src.md_to_doc.gui.main_window import MainWindow
from src.md_to_doc.gui.pages.environment_page import EnvironmentPage
from src.md_to_doc.gui.widgets.navigation_sidebar import NavigationSidebar
from src.md_to_doc.gui.widgets.status_bar import AppStatusBar


def test_build_application_returns_qapplication():
    app = build_application([])
    assert isinstance(app, QApplication)
    assert app.applicationName() == "Markdown 转 Word 工具"


def test_build_application_reuses_existing_qapplication_instance():
    first_app = build_application([])
    second_app = build_application([])
    assert second_app is first_app


def test_build_application_reuses_pytest_qt_qapp_instance(qapp):
    qapp.setApplicationName("temporary-name")
    app = build_application([])
    assert app is qapp
    assert app.applicationName() == "Markdown 转 Word 工具"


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
