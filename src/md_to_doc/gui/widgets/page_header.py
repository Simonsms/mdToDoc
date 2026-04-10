from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget


class PageHeader(QWidget):
    def __init__(
        self,
        title: str,
        subtitle: str,
        button_text: str,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.action_button = QPushButton(button_text, self)

        title_label = QLabel(title, self)
        subtitle_label = QLabel(subtitle, self)
        subtitle_label.setWordWrap(True)

        text_layout = QVBoxLayout()
        text_layout.addWidget(title_label)
        text_layout.addWidget(subtitle_label)

        layout = QHBoxLayout(self)
        layout.addLayout(text_layout, 1)
        layout.addWidget(self.action_button)
