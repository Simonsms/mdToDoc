import pytest
from PySide6.QtWidgets import QApplication, QHBoxLayout

import src.md_to_doc.gui.app as app_module
from src.md_to_doc.gui.app import build_application
from src.md_to_doc.gui.main_window import MainWindow
from src.md_to_doc.gui.pages.placeholder_page import PlaceholderPage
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

    central = window.centralWidget()
    assert central is not None

    layout = central.layout()
    assert isinstance(layout, QHBoxLayout)
    assert layout.count() == 2

    navigation = layout.itemAt(0).widget()
    placeholder = layout.itemAt(1).widget()
    status_bar = window.statusBar()

    assert isinstance(navigation, NavigationSidebar)
    assert isinstance(placeholder, PlaceholderPage)
    assert isinstance(status_bar, AppStatusBar)
    assert not hasattr(window, "navigation_labels")

    labels = [navigation.item(i).text() for i in range(navigation.count())]
    assert labels == [
        "环境检查",
        "转换工作台",
        "批量进度",
        "历史记录",
        "设置",
        "帮助",
    ]
    assert navigation.currentRow() == 0
    current_item = navigation.currentItem()
    assert current_item is not None
    assert current_item.text() == "环境检查"
