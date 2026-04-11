from pathlib import Path

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QFileDialog, QFrame, QPushButton, QVBoxLayout, QWidget

from ..models import GuiSettings
from ..widgets.option_panel import OptionPanel
from ..widgets.page_header import PageHeader
from ..widgets.path_picker_field import PathPickerField


class SettingsPage(QWidget):
    settings_saved = Signal(object)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("pageSurface")
        self._header = PageHeader(
            title="默认设置",
            subtitle="保存后会自动回填到工作台，减少重复选择路径。",
            parent=self,
        )
        self._template_field = PathPickerField(
            "默认模板", "默认使用的 Word 模板文件...", self, button_text="模板"
        )
        self._output_field = PathPickerField(
            "默认输出目录", "默认输出目录...", self, button_text="目录"
        )
        self._config_field = PathPickerField(
            "默认配置文件", "默认样式配置文件...", self, button_text="参数"
        )
        self._options = OptionPanel(self)
        self._save_button = QPushButton("保存默认设置", self)
        self._save_button.setObjectName("primaryButton")

        card = QFrame(self)
        card.setObjectName("pageCard")
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(18, 18, 18, 18)
        card_layout.setSpacing(14)
        card_layout.addWidget(self._template_field)
        card_layout.addWidget(self._output_field)
        card_layout.addWidget(self._config_field)
        card_layout.addWidget(self._options)
        card_layout.addWidget(self._save_button)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 18, 24, 24)
        layout.setSpacing(18)
        layout.addWidget(self._header)
        layout.addWidget(card)
        layout.addStretch(1)

        self._template_field.browse_button.clicked.connect(self._select_template_path)
        self._output_field.browse_button.clicked.connect(self._select_output_path)
        self._config_field.browse_button.clicked.connect(self._select_config_path)
        self._save_button.clicked.connect(self._emit_settings_saved)

    def set_settings(self, settings: GuiSettings) -> None:
        self._template_field.set_text(settings.template_path)
        self._output_field.set_text(settings.output_path)
        self._config_field.set_text(settings.config_path)
        self._options.recursive_checkbox.setChecked(settings.recursive)
        self._options.keep_intermediate_checkbox.setChecked(
            settings.keep_intermediate
        )
        self._options.disable_word_postprocess_checkbox.setChecked(
            settings.disable_word_postprocess
        )

    def current_settings(self) -> GuiSettings:
        return GuiSettings(
            template_path=self._template_field.text(),
            output_path=self._output_field.text(),
            config_path=self._config_field.text(),
            recursive=self._options.recursive_checkbox.isChecked(),
            keep_intermediate=self._options.keep_intermediate_checkbox.isChecked(),
            disable_word_postprocess=self._options.disable_word_postprocess_checkbox.isChecked(),
        )

    def save_button(self) -> QPushButton:
        return self._save_button

    def _emit_settings_saved(self) -> None:
        self.settings_saved.emit(self.current_settings())

    def _select_template_path(self) -> None:
        selected, _ = QFileDialog.getOpenFileName(
            self,
            "选择默认模板文件",
            self._template_field.text() or str(Path.cwd()),
            "Word Template (*.docx *.dotx *.dotm);;All Files (*)",
        )
        if selected:
            self._template_field.set_text(selected)

    def _select_output_path(self) -> None:
        selected = QFileDialog.getExistingDirectory(
            self,
            "选择默认输出目录",
            self._output_field.text() or str(Path.cwd()),
        )
        if selected:
            self._output_field.set_text(selected)

    def _select_config_path(self) -> None:
        selected, _ = QFileDialog.getOpenFileName(
            self,
            "选择默认配置文件",
            self._config_field.text() or str(Path.cwd()),
            "Config Files (*.json *.yaml *.yml);;All Files (*)",
        )
        if selected:
            self._config_field.set_text(selected)
