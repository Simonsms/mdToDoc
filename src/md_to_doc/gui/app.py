from PySide6.QtWidgets import QApplication

from .main_window import MainWindow
from .resources import build_stylesheet


def build_application(argv: list[str]) -> QApplication:
    instance = QApplication.instance()
    if instance is None:
        app = QApplication(argv)
    elif isinstance(instance, QApplication):
        app = instance
    else:
        raise RuntimeError("Existing Qt application instance is not QApplication")

    if app.applicationName() != "Markdown 转 Word 工具":
        app.setApplicationName("Markdown 转 Word 工具")
    if app.styleSheet() != build_stylesheet():
        app.setStyleSheet(build_stylesheet())
    return app


def main(argv: list[str] | None = None) -> int:
    app = build_application([] if argv is None else argv)
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
