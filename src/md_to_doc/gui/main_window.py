from PySide6.QtWidgets import QHBoxLayout, QMainWindow, QWidget

from .pages.environment_page import EnvironmentPage
from .widgets.navigation_sidebar import NavigationSidebar
from .widgets.status_bar import AppStatusBar


class MainWindow(QMainWindow):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._navigation = NavigationSidebar()
        self._content_page = EnvironmentPage()

        shell = QWidget(self)
        layout = QHBoxLayout(shell)
        layout.addWidget(self._navigation)
        layout.addWidget(self._content_page)

        self.setCentralWidget(shell)
        self.setStatusBar(AppStatusBar(self))
