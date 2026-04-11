from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QDragEnterEvent, QDropEvent, QMouseEvent
from PySide6.QtWidgets import (
    QButtonGroup,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QRadioButton,
    QVBoxLayout,
    QWidget,
)

from ..models import ConversionRequest, GuiSettings
from ..widgets.option_panel import OptionPanel
from ..widgets.page_header import PageHeader
from ..widgets.path_picker_field import PathPickerField


class DropZone(QFrame):
    path_dropped = Signal(str)
    clicked = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setAcceptDrops(True)

    def dragEnterEvent(self, event: QDragEnterEvent) -> None:
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
            return
        event.ignore()

    def dropEvent(self, event: QDropEvent) -> None:
        urls = event.mimeData().urls()
        if not urls:
            event.ignore()
            return
        local_path = urls[0].toLocalFile()
        if not local_path:
            event.ignore()
            return
        self.path_dropped.emit(local_path)
        event.acceptProposedAction()

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
        super().mouseReleaseEvent(event)


class WorkspacePage(QWidget):
    conversion_requested = Signal(object)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("pageSurface")
        self._preferred_recursive = False
        self._mode_group = QButtonGroup(self)
        self._single_file_radio = QRadioButton("单文件转换", self)
        self._directory_radio = QRadioButton("批量目录转换", self)
        self._mode_group.addButton(self._single_file_radio)
        self._mode_group.addButton(self._directory_radio)
        self._single_file_radio.setChecked(True)
        self._header = PageHeader(
            title="转换工作台",
            subtitle="从当前工作区发起真实 Markdown 转 Word 转换。",
            parent=self,
        )

        self._source_field = PathPickerField(
            "MARKDOWN 源路径", "选择或输入源文件路径...", self, button_text="浏览"
        )
        self._template_field = PathPickerField(
            "WORD 模板文件 (.DOTX)", "选择企业标准文档模板...", self, button_text="模板"
        )
        self._output_field = PathPickerField(
            "输出保存目录", "默认当前目录 /output", self, button_text="目录"
        )
        self._config_field = PathPickerField(
            "可选配置文件 (.JSON/.YAML)", "高级样式注入配置...", self, button_text="参数"
        )
        self._option_panel = OptionPanel(self)
        self._validation_label = QLabel(self)
        self._validation_label.setObjectName("mutedText")
        self._start_button = QPushButton("开始转换", self)
        self._start_button.setObjectName("primaryButton")

        mode_layout = QHBoxLayout()
        mode_layout.setContentsMargins(0, 0, 0, 0)
        mode_layout.setSpacing(10)
        mode_layout.addWidget(self._single_file_radio)
        mode_layout.addWidget(self._directory_radio)
        mode_layout.addStretch(1)

        self._drop_zone = DropZone(self)
        self._drop_zone.setObjectName("dropZone")
        dropzone_layout = QVBoxLayout(self._drop_zone)
        dropzone_layout.setContentsMargins(20, 28, 20, 28)
        dropzone_layout.setSpacing(8)
        dropzone_icon = QLabel("☁", self._drop_zone)
        dropzone_icon.setObjectName("dropZoneIcon")
        dropzone_text = QLabel("点击或拖拽文件到此处", self._drop_zone)
        dropzone_text.setObjectName("dropZoneTitle")
        dropzone_hint = QLabel("支持 .md、.markdown、.txt 格式", self._drop_zone)
        dropzone_hint.setObjectName("mutedText")
        for widget in (dropzone_icon, dropzone_text, dropzone_hint):
            dropzone_layout.addWidget(widget, alignment=Qt.AlignmentFlag.AlignHCenter)

        left_panel = QFrame(self)
        left_panel.setObjectName("pageCard")
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(18, 18, 18, 18)
        left_layout.setSpacing(16)
        left_layout.addLayout(mode_layout)
        left_layout.addWidget(self._drop_zone)
        left_layout.addWidget(self._source_field)
        left_layout.addWidget(self._template_field)
        left_layout.addWidget(self._output_field)
        left_layout.addWidget(self._config_field)
        left_layout.addWidget(self._validation_label)
        left_layout.addStretch(1)

        env_panel = QFrame(self)
        env_panel.setObjectName("pageCard")
        env_layout = QVBoxLayout(env_panel)
        env_layout.setContentsMargins(18, 18, 18, 18)
        env_layout.setSpacing(12)
        env_title = QLabel("当前环境", env_panel)
        env_title.setObjectName("sectionTitle")
        env_layout.addWidget(env_title)
        for label_text, value_text in (
            ("当前模板", "企业标准_v4.dotx"),
            ("转换引擎", "Pandoc 3.1.2"),
            ("输出策略", "自动重命名"),
        ):
            item_label = QLabel(label_text, env_panel)
            item_label.setObjectName("fieldLabel")
            item_value = QLabel(value_text, env_panel)
            item_value.setObjectName("envValue")
            env_layout.addWidget(item_label)
            env_layout.addWidget(item_value)
        env_layout.addStretch(1)

        right_layout = QVBoxLayout()
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(16)
        right_layout.addWidget(self._option_panel)
        right_layout.addWidget(env_panel)
        right_layout.addWidget(self._start_button)
        right_layout.addStretch(1)

        content_layout = QHBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(18)
        content_layout.addWidget(left_panel, 3)
        content_layout.addLayout(right_layout, 1)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 18, 24, 24)
        layout.setSpacing(18)
        layout.addWidget(self._header)
        layout.addLayout(content_layout)
        layout.addStretch(1)

        self._single_file_radio.toggled.connect(self._refresh_state)
        self._directory_radio.toggled.connect(self._refresh_state)
        self._source_field.line_edit.textChanged.connect(self._refresh_state)
        self._template_field.line_edit.textChanged.connect(self._refresh_state)
        self._output_field.line_edit.textChanged.connect(self._refresh_state)
        self._config_field.line_edit.textChanged.connect(self._refresh_state)
        self._source_field.browse_button.clicked.connect(self._select_source_path)
        self._template_field.browse_button.clicked.connect(self._select_template_path)
        self._output_field.browse_button.clicked.connect(self._select_output_path)
        self._config_field.browse_button.clicked.connect(self._select_config_path)
        self._drop_zone.clicked.connect(self._select_source_path)
        self._drop_zone.path_dropped.connect(self.set_source_path)
        self._start_button.clicked.connect(self._emit_conversion_request)

        self._refresh_state()

    def set_mode(self, value: str) -> None:
        if value == "single_file":
            self._single_file_radio.setChecked(True)
            return
        if value == "directory":
            self._directory_radio.setChecked(True)
            return
        raise ValueError(f"Unsupported mode: {value}")

    def set_source_path(self, value: str) -> None:
        self._source_field.set_text(value)

    def set_template_path(self, value: str) -> None:
        self._template_field.set_text(value)

    def set_output_path(self, value: str) -> None:
        self._output_field.set_text(value)

    def set_config_path(self, value: str) -> None:
        self._config_field.set_text(value)

    def start_button(self) -> QPushButton:
        return self._start_button

    def source_picker_button(self) -> QPushButton:
        return self._source_field.browse_button

    def source_path(self) -> str:
        return self._source_field.text()

    def template_path(self) -> str:
        return self._template_field.text()

    def output_path(self) -> str:
        return self._output_field.text()

    def config_path(self) -> str:
        return self._config_field.text()

    def drop_zone(self) -> DropZone:
        return self._drop_zone

    def option_panel(self) -> OptionPanel:
        return self._option_panel

    def validation_message(self) -> str:
        return self._validation_label.text()

    def apply_settings(self, settings: GuiSettings) -> None:
        self._preferred_recursive = settings.recursive
        self.set_template_path(settings.template_path)
        self.set_output_path(settings.output_path)
        self.set_config_path(settings.config_path)
        self._option_panel.keep_intermediate_checkbox.setChecked(
            settings.keep_intermediate
        )
        self._option_panel.disable_word_postprocess_checkbox.setChecked(
            settings.disable_word_postprocess
        )
        self._refresh_state()
        self._preferred_recursive = settings.recursive
        if self._current_mode() == "directory":
            self._option_panel.recursive_checkbox.setChecked(settings.recursive)

    def apply_request(self, request: ConversionRequest) -> None:
        self._preferred_recursive = request.recursive
        self.set_mode(request.mode)
        self.set_source_path(request.source_path)
        self.set_template_path(request.template_path)
        self.set_output_path(request.output_path)
        self.set_config_path(request.config_path or "")
        self._option_panel.keep_intermediate_checkbox.setChecked(
            request.keep_intermediate
        )
        self._option_panel.disable_word_postprocess_checkbox.setChecked(
            request.disable_word_postprocess
        )
        if request.mode == "directory":
            self._option_panel.recursive_checkbox.setChecked(request.recursive)
        self._refresh_state()

    def current_request(self) -> ConversionRequest | None:
        if self._validation_error() is not None:
            return None

        return ConversionRequest(
            mode=self._current_mode(),
            source_path=self._source_field.text(),
            template_path=self._template_field.text(),
            output_path=self._output_field.text(),
            recursive=self._option_panel.recursive_checkbox.isChecked(),
            keep_intermediate=self._option_panel.keep_intermediate_checkbox.isChecked(),
            disable_word_postprocess=self._option_panel.disable_word_postprocess_checkbox.isChecked(),
            config_path=self._config_field.text() or None,
        )

    def _current_mode(self) -> str:
        if self._directory_radio.isChecked():
            return "directory"
        return "single_file"

    def _refresh_state(self) -> None:
        is_directory_mode = self._current_mode() == "directory"
        recursive_checkbox = self._option_panel.recursive_checkbox
        was_enabled = recursive_checkbox.isEnabled()
        recursive_checkbox.setEnabled(is_directory_mode)
        if not is_directory_mode:
            self._preferred_recursive = recursive_checkbox.isChecked()
            recursive_checkbox.setChecked(False)
        elif not was_enabled:
            recursive_checkbox.setChecked(self._preferred_recursive)

        error = self._validation_error()
        if error is None:
            self._validation_label.setText("已准备好开始转换")
            self._start_button.setEnabled(True)
            return

        self._validation_label.setText(error)
        self._start_button.setEnabled(False)

    def _validation_error(self) -> str | None:
        source_path = self._source_field.text()
        if not source_path:
            return "请输入 Markdown 输入路径"

        source = Path(source_path)
        if not source.exists():
            return "Markdown 输入路径不存在"

        if self._current_mode() == "single_file" and not source.is_file():
            return "单文件模式要求输入路径是文件"

        if self._current_mode() == "directory" and not source.is_dir():
            return "目录模式要求输入路径是目录"

        template_path = self._template_field.text()
        if not template_path:
            return "请输入模板路径"

        template = Path(template_path)
        if not template.exists():
            return "模板路径不存在"

        output_path = self._output_field.text()
        if not output_path:
            return "请输入输出路径"

        output = Path(output_path)
        if not output.exists():
            return "输出路径不存在"

        return None

    def _emit_conversion_request(self) -> None:
        request = self.current_request()
        if request is None:
            return
        self.conversion_requested.emit(request)

    def _select_source_path(self) -> None:
        if self._current_mode() == "directory":
            selected = QFileDialog.getExistingDirectory(
                self,
                "选择 Markdown 源目录",
                self._source_field.text() or str(Path.cwd()),
            )
        else:
            selected, _ = QFileDialog.getOpenFileName(
                self,
                "选择 Markdown 源文件",
                self._source_field.text() or str(Path.cwd()),
                "Markdown Files (*.md *.markdown *.txt);;All Files (*)",
            )
        if selected:
            self.set_source_path(selected)

    def _select_template_path(self) -> None:
        selected, _ = QFileDialog.getOpenFileName(
            self,
            "选择 Word 模板文件",
            self._template_field.text() or str(Path.cwd()),
            "Word Template (*.docx *.dotx *.dotm);;All Files (*)",
        )
        if selected:
            self.set_template_path(selected)

    def _select_output_path(self) -> None:
        selected = QFileDialog.getExistingDirectory(
            self,
            "选择输出目录",
            self._output_field.text() or str(Path.cwd()),
        )
        if selected:
            self.set_output_path(selected)

    def _select_config_path(self) -> None:
        selected, _ = QFileDialog.getOpenFileName(
            self,
            "选择配置文件",
            self._config_field.text() or str(Path.cwd()),
            "Config Files (*.json *.yaml *.yml);;All Files (*)",
        )
        if selected:
            self._config_field.set_text(selected)
