from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget


class PageHeader(QWidget):
    def __init__(
        self,
        title: str,
        subtitle: str,
        button_text: str | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("pageHeader")
        self.action_button = QPushButton(self)
        self.action_button.setObjectName("pageHeaderButton")

        self.title_label = QLabel(title, self)
        self.title_label.setObjectName("pageTitle")
        self.subtitle_label = QLabel(subtitle, self)
        self.subtitle_label.setObjectName("pageSubtitle")
        self.subtitle_label.setWordWrap(True)
        self.subtitle_label.setAlignment(
            Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
        )

        text_layout = QVBoxLayout()
        text_layout.setContentsMargins(0, 0, 0, 0)
        text_layout.setSpacing(4)
        text_layout.addWidget(self.title_label)
        text_layout.addWidget(self.subtitle_label)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(16)
        layout.addLayout(text_layout, 1)
        layout.addWidget(self.action_button, alignment=Qt.AlignmentFlag.AlignTop)

        if button_text:
            self.action_button.setText(button_text)
        else:
            self.action_button.hide()
