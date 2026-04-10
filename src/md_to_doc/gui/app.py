from PySide6.QtWidgets import QApplication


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
    return app
