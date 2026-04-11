from PySide6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QPushButton, QWidget


class PathPickerField(QWidget):
    def __init__(
        self,
        label_text: str,
        placeholder: str,
        parent: QWidget | None = None,
        button_text: str = "浏览",
    ) -> None:
        super().__init__(parent)
        self.setObjectName("pathPickerField")
        self._label = QLabel(label_text, self)
        self._label.setObjectName("fieldLabel")
        self._line_edit = QLineEdit(self)
        self._line_edit.setObjectName("fieldInput")
        self._line_edit.setPlaceholderText(placeholder)
        self._browse_button = QPushButton(button_text, self)
        self._browse_button.setObjectName("pickerButton")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)
        layout.addWidget(self._label)
        layout.addWidget(self._line_edit, stretch=1)
        layout.addWidget(self._browse_button)

    def text(self) -> str:
        return self._line_edit.text().strip()

    def set_text(self, value: str) -> None:
        self._line_edit.setText(value)

    def set_button_text(self, value: str) -> None:
        self._browse_button.setText(value)

    @property
    def browse_button(self) -> QPushButton:
        return self._browse_button

    @property
    def line_edit(self) -> QLineEdit:
        return self._line_edit
