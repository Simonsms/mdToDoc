# GUI Workspace Page Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 为 `feature/gui` 分支补齐 `转换工作台` 页面，完成表单输入、轻量路径校验、`ConversionRequest` 生成，以及主窗口状态栏联动。

**Architecture:** `WorkspacePage` 只负责表单状态、校验和发出结构化请求，不直接拉起 CLI。`MainWindow` 负责页面挂载、导航切换和接收启动事件，通过状态栏反映请求已创建。路径输入和选项勾选拆成小组件，避免工作台页膨胀。

**Tech Stack:** Python 3.13、PySide6、pytest、pytest-qt、现有 `src/md_to_doc/gui` 页面/组件骨架

---

## 文件结构

### 新增文件

- Create: `src/md_to_doc/gui/pages/workspace_page.py`
- Create: `src/md_to_doc/gui/widgets/path_picker_field.py`
- Create: `src/md_to_doc/gui/widgets/option_panel.py`
- Create: `tests/gui/test_workspace_page.py`

### 修改文件

- Modify: `src/md_to_doc/gui/main_window.py`
- Modify: `src/md_to_doc/gui/widgets/status_bar.py`
- Modify: `tests/gui/test_main_window.py`

### 保持不变

- Keep: `src/md_to_doc/gui/models.py`
  - 继续复用已有 `ConversionRequest`
- Keep: `src/md_to_doc/gui/pages/environment_page.py`
  - 不在工作台页重复环境检查职责

## Task 1: 建立工作台页的最小测试骨架

**Files:**
- Create: `tests/gui/test_workspace_page.py`

- [ ] **Step 1: 写失败测试，验证空表单时开始按钮禁用**

```python
from src.md_to_doc.gui.pages.workspace_page import WorkspacePage


def test_workspace_page_disables_start_when_required_fields_missing(qtbot):
    page = WorkspacePage()
    qtbot.addWidget(page)

    assert page.start_button().isEnabled() is False
    assert "请输入 Markdown 输入路径" in page.validation_message()
```

- [ ] **Step 2: 运行测试，确认失败**

Run:

```powershell
pytest tests/gui/test_workspace_page.py::test_workspace_page_disables_start_when_required_fields_missing -v
```

Expected:

- FAIL
- 报错 `ModuleNotFoundError` 或 `cannot import name 'WorkspacePage'`

- [ ] **Step 3: 补第二个失败测试，验证填齐字段后可启动**

```python
def test_workspace_page_enables_start_when_required_fields_are_valid(qtbot, tmp_path):
    source_file = tmp_path / "demo.md"
    template_file = tmp_path / "template.docx"
    output_dir = tmp_path / "output"
    source_file.write_text("# demo", encoding="utf-8")
    template_file.write_text("template", encoding="utf-8")
    output_dir.mkdir()

    page = WorkspacePage()
    qtbot.addWidget(page)
    page.set_mode("single_file")
    page.set_source_path(str(source_file))
    page.set_template_path(str(template_file))
    page.set_output_path(str(output_dir))

    assert page.start_button().isEnabled() is True
    assert page.validation_message() == "已准备好开始转换"
```

- [ ] **Step 4: 再次运行测试，确认仍失败**

Run:

```powershell
pytest tests/gui/test_workspace_page.py -v
```

Expected:

- FAIL

- [ ] **Step 5: 提交测试骨架**

```powershell
git add tests/gui/test_workspace_page.py
git commit -m "test: define workspace page validation behavior"
```

## Task 2: 实现路径输入组件和选项组件

**Files:**
- Create: `src/md_to_doc/gui/widgets/path_picker_field.py`
- Create: `src/md_to_doc/gui/widgets/option_panel.py`
- Modify: `tests/gui/test_workspace_page.py`

- [ ] **Step 1: 追加失败测试，验证模式切换会禁用递归选项**

Append to `tests/gui/test_workspace_page.py`:

```python
def test_workspace_page_disables_recursive_option_in_single_file_mode(qtbot):
    page = WorkspacePage()
    qtbot.addWidget(page)

    page.set_mode("single_file")
    assert page.option_panel().recursive_checkbox.isEnabled() is False
    assert page.option_panel().recursive_checkbox.isChecked() is False

    page.set_mode("directory")
    assert page.option_panel().recursive_checkbox.isEnabled() is True
```

- [ ] **Step 2: 运行测试，确认失败**

Run:

```powershell
pytest tests/gui/test_workspace_page.py::test_workspace_page_disables_recursive_option_in_single_file_mode -v
```

Expected:

- FAIL

- [ ] **Step 3: 写最小组件实现**

Create `src/md_to_doc/gui/widgets/path_picker_field.py`:

```python
from PySide6.QtWidgets import QHBoxLayout, QLabel, QLineEdit, QPushButton, QWidget


class PathPickerField(QWidget):
    def __init__(self, label_text: str, placeholder: str, parent=None) -> None:
        super().__init__(parent)
        self._label = QLabel(label_text, self)
        self._line_edit = QLineEdit(self)
        self._line_edit.setPlaceholderText(placeholder)
        self._browse_button = QPushButton("浏览", self)

        layout = QHBoxLayout(self)
        layout.addWidget(self._label)
        layout.addWidget(self._line_edit, stretch=1)
        layout.addWidget(self._browse_button)

    def text(self) -> str:
        return self._line_edit.text().strip()

    def set_text(self, value: str) -> None:
        self._line_edit.setText(value)

    @property
    def line_edit(self) -> QLineEdit:
        return self._line_edit
```

Create `src/md_to_doc/gui/widgets/option_panel.py`:

```python
from PySide6.QtWidgets import QCheckBox, QVBoxLayout, QWidget


class OptionPanel(QWidget):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.recursive_checkbox = QCheckBox("递归扫描子目录", self)
        self.keep_intermediate_checkbox = QCheckBox("保留中间文件", self)
        self.disable_word_postprocess_checkbox = QCheckBox("关闭 Word 后处理", self)

        layout = QVBoxLayout(self)
        layout.addWidget(self.recursive_checkbox)
        layout.addWidget(self.keep_intermediate_checkbox)
        layout.addWidget(self.disable_word_postprocess_checkbox)
```

- [ ] **Step 4: 运行测试，确认仍失败但报错前进到 `WorkspacePage` 缺失**

Run:

```powershell
pytest tests/gui/test_workspace_page.py -v
```

Expected:

- FAIL
- 不再报组件导入缺失

- [ ] **Step 5: 提交组件**

```powershell
git add src/md_to_doc/gui/widgets/path_picker_field.py src/md_to_doc/gui/widgets/option_panel.py tests/gui/test_workspace_page.py
git commit -m "feat: add workspace input widgets"
```

## Task 3: 实现 `WorkspacePage` 的表单、校验和请求生成

**Files:**
- Create: `src/md_to_doc/gui/pages/workspace_page.py`
- Modify: `tests/gui/test_workspace_page.py`

- [ ] **Step 1: 追加失败测试，验证点击开始会发出结构化请求**

Append to `tests/gui/test_workspace_page.py`:

```python
def test_workspace_page_emits_conversion_request_on_start(qtbot, tmp_path):
    source_dir = tmp_path / "docs"
    template_file = tmp_path / "template.docx"
    output_dir = tmp_path / "out"
    source_dir.mkdir()
    template_file.write_text("template", encoding="utf-8")
    output_dir.mkdir()

    page = WorkspacePage()
    qtbot.addWidget(page)
    page.set_mode("directory")
    page.set_source_path(str(source_dir))
    page.set_template_path(str(template_file))
    page.set_output_path(str(output_dir))
    page.option_panel().recursive_checkbox.setChecked(True)

    captured = []
    page.conversion_requested.connect(captured.append)

    qtbot.mouseClick(page.start_button(), Qt.MouseButton.LeftButton)

    assert len(captured) == 1
    request = captured[0]
    assert request.mode == "directory"
    assert request.source_path == str(source_dir)
    assert request.recursive is True
```

- [ ] **Step 2: 运行测试，确认失败**

Run:

```powershell
pytest tests/gui/test_workspace_page.py::test_workspace_page_emits_conversion_request_on_start -v
```

Expected:

- FAIL

- [ ] **Step 3: 写最小 `WorkspacePage` 实现**

Create `src/md_to_doc/gui/pages/workspace_page.py`:

```python
from pathlib import Path

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QButtonGroup,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QRadioButton,
    QVBoxLayout,
    QWidget,
)

from ..models import ConversionRequest
from ..widgets.option_panel import OptionPanel
from ..widgets.path_picker_field import PathPickerField


class WorkspacePage(QWidget):
    conversion_requested = Signal(ConversionRequest)

    # 这里实现模式切换、字段读取、轻量路径校验、按钮状态联动
```

实现要求：

- 默认模式为 `single_file`
- 暴露：
  - `set_mode(value: str)`
  - `set_source_path(value: str)`
  - `set_template_path(value: str)`
  - `set_output_path(value: str)`
  - `start_button()`
  - `option_panel()`
  - `validation_message()`
  - `current_request()`
- 校验规则：
  - 输入路径不能为空且存在
  - 模板路径不能为空且存在
  - 输出路径不能为空且存在
  - `single_file` 要求输入路径是文件
  - `directory` 要求输入路径是目录
  - `single_file` 时递归勾选禁用并归零
- 成功时状态文案固定为 `已准备好开始转换`

- [ ] **Step 4: 跑页面测试，确认通过**

Run:

```powershell
pytest tests/gui/test_workspace_page.py -v
```

Expected:

- PASS

- [ ] **Step 5: 提交工作台页**

```powershell
git add src/md_to_doc/gui/pages/workspace_page.py tests/gui/test_workspace_page.py
git commit -m "feat: add workspace page form and validation"
```

## Task 4: 将 `WorkspacePage` 接入主窗口并联动状态栏

**Files:**
- Modify: `src/md_to_doc/gui/main_window.py`
- Modify: `src/md_to_doc/gui/widgets/status_bar.py`
- Modify: `tests/gui/test_main_window.py`

- [ ] **Step 1: 追加失败测试，验证主窗口包含工作台页并能更新状态栏**

Append to `tests/gui/test_main_window.py`:

```python
from src.md_to_doc.gui.pages.workspace_page import WorkspacePage


def test_main_window_updates_status_bar_when_workspace_request_is_created(qtbot, tmp_path):
    source_file = tmp_path / "demo.md"
    template_file = tmp_path / "template.docx"
    output_dir = tmp_path / "out"
    source_file.write_text("# demo", encoding="utf-8")
    template_file.write_text("template", encoding="utf-8")
    output_dir.mkdir()

    window = MainWindow()
    qtbot.addWidget(window)
    workspace_page = window.findChild(WorkspacePage)
    assert workspace_page is not None

    workspace_page.set_mode("single_file")
    workspace_page.set_source_path(str(source_file))
    workspace_page.set_template_path(str(template_file))
    workspace_page.set_output_path(str(output_dir))

    qtbot.mouseClick(workspace_page.start_button(), Qt.MouseButton.LeftButton)

    assert "已创建转换请求" in window.statusBar().currentMessage()
```

- [ ] **Step 2: 运行测试，确认失败**

Run:

```powershell
pytest tests/gui/test_main_window.py::test_main_window_updates_status_bar_when_workspace_request_is_created -v
```

Expected:

- FAIL

- [ ] **Step 3: 修改主窗口和状态栏最小实现**

Modify `src/md_to_doc/gui/widgets/status_bar.py`:

```python
class AppStatusBar(QStatusBar):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.show_ready()

    def show_ready(self) -> None:
        self.showMessage("就绪")

    def show_workspace_request_created(self, mode: str) -> None:
        mode_label = "单文件" if mode == "single_file" else "目录"
        self.showMessage(f"已创建转换请求：{mode_label}模式")
```

Modify `src/md_to_doc/gui/main_window.py`:

```python
from PySide6.QtWidgets import QHBoxLayout, QMainWindow, QStackedWidget, QWidget

from .pages.environment_page import EnvironmentPage
from .pages.placeholder_page import PlaceholderPage
from .pages.workspace_page import WorkspacePage


class MainWindow(QMainWindow):
    # 这里改成 stacked content，挂上 env / workspace / placeholders
    # 并把 workspace_page.conversion_requested 连接到状态栏
```

实现要求：

- 内容区切到 `QStackedWidget`
- 至少挂 3 类页面：
  - `EnvironmentPage`
  - `WorkspacePage`
  - 其他导航项占位页
- 导航切换时同步切换内容页
- 接到 `conversion_requested` 时调用状态栏更新方法

- [ ] **Step 4: 运行主窗口测试，确认通过**

Run:

```powershell
pytest tests/gui/test_main_window.py -v
```

Expected:

- PASS

- [ ] **Step 5: 提交主窗口接线**

```powershell
git add src/md_to_doc/gui/main_window.py src/md_to_doc/gui/widgets/status_bar.py tests/gui/test_main_window.py
git commit -m "feat: wire workspace page into main window"
```

## Task 5: 做一次 GUI 相关回归验证

**Files:**
- Test: `tests/gui/test_main_window.py`
- Test: `tests/gui/test_workspace_page.py`
- Test: `tests/gui/test_environment_page.py`
- Test: `tests/gui/test_check_service.py`
- Test: `tests/gui/test_log_parser.py`
- Test: `tests/gui/test_models.py`

- [ ] **Step 1: 运行 GUI 测试集**

Run:

```powershell
pytest tests/gui -v
```

Expected:

- PASS
- 工作台页和主窗口相关测试全部通过

- [ ] **Step 2: 运行全量测试回归**

Run:

```powershell
pytest -q
```

Expected:

- PASS

- [ ] **Step 3: 手工启动 GUI 做一次冒烟验证**

Run:

```powershell
python -c "from src.md_to_doc.gui.app import build_application; from src.md_to_doc.gui.main_window import MainWindow; app = build_application([]); win = MainWindow(); win.show(); app.exec()"
```

检查：

- 左侧导航可以切换
- `转换工作台` 页面可见
- 空表单时开始按钮禁用
- 填入真实存在路径后开始按钮启用
- 点击开始后状态栏更新为“已创建转换请求”

- [ ] **Step 4: 提交最终回归结果**

```powershell
git add src/md_to_doc/gui/pages/workspace_page.py src/md_to_doc/gui/widgets/path_picker_field.py src/md_to_doc/gui/widgets/option_panel.py src/md_to_doc/gui/main_window.py src/md_to_doc/gui/widgets/status_bar.py tests/gui/test_workspace_page.py tests/gui/test_main_window.py
git commit -m "feat: complete gui workspace page flow"
```
