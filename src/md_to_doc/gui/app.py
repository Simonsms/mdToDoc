from PySide6.QtWidgets import QApplication


def build_application(argv: list[str]) -> QApplication:
    app = QApplication(argv)
    app.setApplicationName("Markdown 转 Word 工具")
    return app
