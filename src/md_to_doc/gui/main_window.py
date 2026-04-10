from PySide6.QtWidgets import QHBoxLayout, QMainWindow, QWidget

from .pages.placeholder_page import PlaceholderPage
from .widgets.navigation_sidebar import NavigationSidebar
from .widgets.status_bar import AppStatusBar


class MainWindow(QMainWindow):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self._navigation = NavigationSidebar()
        self._navigation.addItems(NavigationSidebar.ITEMS)

        shell = QWidget(self)
        layout = QHBoxLayout(shell)
        layout.addWidget(self._navigation)
        layout.addWidget(PlaceholderPage("功能建设中"))

        self.setCentralWidget(shell)
        self.setStatusBar(AppStatusBar(self))

    def navigation_labels(self) -> list[str]:
        return [self._navigation.item(i).text() for i in range(self._navigation.count())]
