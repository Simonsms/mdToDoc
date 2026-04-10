from PySide6.QtWidgets import QApplication


def build_application(argv: list[str]) -> QApplication:
    app = QApplication.instance()
    if app is None:
        app = QApplication(argv)

    if app.applicationName() != "Markdown 转 Word 工具":
        app.setApplicationName("Markdown 转 Word 工具")
    return app
