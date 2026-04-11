from PySide6.QtWidgets import QCheckBox, QLabel, QVBoxLayout, QWidget


class OptionPanel(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("optionPanel")
        self._title_label = QLabel("高级参数", self)
        self._title_label.setObjectName("sectionTitle")
        self.recursive_checkbox = QCheckBox("递归扫描子目录", self)
        self.keep_intermediate_checkbox = QCheckBox("保留中间文件", self)
        self.disable_word_postprocess_checkbox = QCheckBox("跳过 Word 排版后处理", self)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(10)
        layout.addWidget(self._title_label)
        layout.addWidget(self.recursive_checkbox)
        layout.addWidget(self.keep_intermediate_checkbox)
        layout.addWidget(self.disable_word_postprocess_checkbox)
        layout.addStretch(1)
