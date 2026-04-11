# Markdown 转 Word 工具桌面 GUI Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 构建一个基于 `PySide6` 的 Windows 桌面 GUI，复用现有 CLI 转换链路，完成环境检查、单文件/批量转换、实时日志、打开输出目录和任务进度展示。

**Architecture:** GUI 采用三层结构：Qt 界面层负责页面与组件渲染，GUI 应用服务层负责子进程控制、日志解析与状态同步，现有 CLI/转换链路继续作为底层执行内核。第一版只接稳定能力，不重写转换主流程，不做历史记录真实功能，不做打包发布。

**Tech Stack:** Python 3.13、PySide6、pytest、pytest-qt、QProcess、现有 `main.py check/convert` CLI、Windows Shell

---

## 文件结构

### 现有文件修改

- Modify: `pyproject.toml`
- Modify: `README.md`
- Modify: `src/md_to_doc/__init__.py`

### GUI 入口与应用层

- Create: `src/md_to_doc/gui/__init__.py`
- Create: `src/md_to_doc/gui/app.py`
- Create: `src/md_to_doc/gui/main_window.py`
- Create: `src/md_to_doc/gui/app_state.py`
- Create: `src/md_to_doc/gui/models.py`
- Create: `src/md_to_doc/gui/signals.py`

### GUI 服务层

- Create: `src/md_to_doc/gui/services/__init__.py`
- Create: `src/md_to_doc/gui/services/process_runner.py`
- Create: `src/md_to_doc/gui/services/check_service.py`
- Create: `src/md_to_doc/gui/services/conversion_service.py`
- Create: `src/md_to_doc/gui/services/log_parser.py`
- Create: `src/md_to_doc/gui/services/path_actions.py`

### GUI 页面

- Create: `src/md_to_doc/gui/pages/__init__.py`
- Create: `src/md_to_doc/gui/pages/environment_page.py`
- Create: `src/md_to_doc/gui/pages/workspace_page.py`
- Create: `src/md_to_doc/gui/pages/progress_page.py`
- Create: `src/md_to_doc/gui/pages/placeholder_page.py`

### GUI 组件

- Create: `src/md_to_doc/gui/widgets/__init__.py`
- Create: `src/md_to_doc/gui/widgets/navigation_sidebar.py`
- Create: `src/md_to_doc/gui/widgets/page_header.py`
- Create: `src/md_to_doc/gui/widgets/status_card.py`
- Create: `src/md_to_doc/gui/widgets/path_picker_field.py`
- Create: `src/md_to_doc/gui/widgets/option_panel.py`
- Create: `src/md_to_doc/gui/widgets/task_summary_panel.py`
- Create: `src/md_to_doc/gui/widgets/task_table.py`
- Create: `src/md_to_doc/gui/widgets/log_viewer.py`
- Create: `src/md_to_doc/gui/widgets/status_bar.py`

### GUI 样式与资源

- Create: `src/md_to_doc/gui/resources/__init__.py`
- Create: `src/md_to_doc/gui/resources/theme.py`

### 测试

- Create: `tests/gui/conftest.py`
- Create: `tests/gui/test_models.py`
- Create: `tests/gui/test_log_parser.py`
- Create: `tests/gui/test_check_service.py`
- Create: `tests/gui/test_conversion_service.py`
- Create: `tests/gui/test_workspace_page.py`
- Create: `tests/gui/test_progress_page.py`
- Create: `tests/gui/test_main_window.py`

### 文档

- Existing: `docs/superpowers/specs/2026-04-10-gui-desktop-design.md`
- Existing: `docs/superpowers/plans/2026-04-10-gui-desktop-implementation-plan.md`

## Task 1: 初始化 GUI 依赖、目录结构与最小启动入口

**Files:**
- Modify: `pyproject.toml`
- Create: `src/md_to_doc/gui/__init__.py`
- Create: `src/md_to_doc/gui/app.py`
- Create: `tests/gui/conftest.py`
- Create: `tests/gui/test_main_window.py`

- [ ] **Step 1: 写失败测试，验证 GUI 应用入口可创建 Qt 应用**

Create `tests/gui/test_main_window.py`:

```python
from src.md_to_doc.gui.app import build_application


def test_build_application_returns_qapplication():
    app = build_application([])
    assert app.applicationName() == "Markdown 转 Word 工具"
```

- [ ] **Step 2: 运行测试，确认失败**

Run:

```powershell
pytest tests/gui/test_main_window.py::test_build_application_returns_qapplication -v
```

Expected:

- FAIL
- 报错 `ModuleNotFoundError: No module named 'src.md_to_doc.gui'`

- [ ] **Step 3: 补充 GUI 依赖**

Modify `pyproject.toml`:

```toml
[project]
dependencies = [
  "PyYAML>=6.0",
  "pywin32>=306",
  "PySide6>=6.8",
]

[project.optional-dependencies]
dev = [
  "pytest>=8.0",
  "pytest-qt>=4.4",
]
```

- [ ] **Step 4: 写最小 GUI 入口**

Create `src/md_to_doc/gui/app.py`:

```python
from PySide6.QtWidgets import QApplication


def build_application(argv: list[str]) -> QApplication:
    app = QApplication(argv)
    app.setApplicationName("Markdown 转 Word 工具")
    return app
```

- [ ] **Step 5: 再次运行测试，确认通过**

Run:

```powershell
pytest tests/gui/test_main_window.py::test_build_application_returns_qapplication -v
```

Expected:

- PASS

- [ ] **Step 6: 提交**

Run:

```powershell
git add pyproject.toml src/md_to_doc/gui/__init__.py src/md_to_doc/gui/app.py tests/gui/conftest.py tests/gui/test_main_window.py
git commit -m "chore: bootstrap pyside6 gui scaffold"
```

## Task 2: 建立 GUI 状态模型与日志解析基础

**Files:**
- Create: `src/md_to_doc/gui/models.py`
- Create: `src/md_to_doc/gui/app_state.py`
- Create: `src/md_to_doc/gui/services/log_parser.py`
- Create: `tests/gui/test_models.py`
- Create: `tests/gui/test_log_parser.py`

- [ ] **Step 1: 写失败测试，覆盖转换请求模型**

Create `tests/gui/test_models.py`:

```python
from src.md_to_doc.gui.models import ConversionRequest


def test_conversion_request_keeps_mode_and_paths():
    request = ConversionRequest(
        mode="single_file",
        source_path="E:/docs/demo.md",
        template_path="E:/tpl/template.docx",
        output_path="E:/out",
        config_path="E:/config/mapping.yaml",
        recursive=False,
        keep_intermediate=False,
        disable_word_postprocess=False,
    )
    assert request.mode == "single_file"
    assert request.source_path.endswith("demo.md")
```

- [ ] **Step 2: 写失败测试，覆盖日志级别解析**

Create `tests/gui/test_log_parser.py`:

```python
from src.md_to_doc.gui.services.log_parser import parse_log_line


def test_parse_log_line_marks_error_lines():
    entry = parse_log_line("demo.md | pandoc | fail | template not found")
    assert entry.level == "error"
    assert "template not found" in entry.message
```

- [ ] **Step 3: 运行测试，确认失败**

Run:

```powershell
pytest tests/gui/test_models.py tests/gui/test_log_parser.py -v
```

Expected:

- FAIL
- 报错缺少模型或解析函数

- [ ] **Step 4: 实现最小模型与解析器**

Create `src/md_to_doc/gui/models.py`:

```python
from dataclasses import dataclass, field


@dataclass(slots=True)
class ConversionRequest:
    mode: str
    source_path: str
    template_path: str
    output_path: str
    config_path: str
    recursive: bool
    keep_intermediate: bool
    disable_word_postprocess: bool


@dataclass(slots=True)
class LogEntry:
    level: str
    message: str
    raw_line: str
```

Create `src/md_to_doc/gui/services/log_parser.py`:

```python
from src.md_to_doc.gui.models import LogEntry


def parse_log_line(line: str) -> LogEntry:
    lowered = line.lower()
    level = "info"
    if "| fail |" in lowered or "error" in lowered:
        level = "error"
    elif "| ok |" in lowered or "success" in lowered:
        level = "success"
    return LogEntry(level=level, message=line.strip(), raw_line=line)
```

- [ ] **Step 5: 运行测试，确认通过**

Run:

```powershell
pytest tests/gui/test_models.py tests/gui/test_log_parser.py -v
```

Expected:

- PASS

- [ ] **Step 6: 提交**

Run:

```powershell
git add src/md_to_doc/gui/models.py src/md_to_doc/gui/app_state.py src/md_to_doc/gui/services/log_parser.py tests/gui/test_models.py tests/gui/test_log_parser.py
git commit -m "feat: add gui state models and log parser"
```

## Task 3: 实现主窗口、左侧导航与占位页

**Files:**
- Create: `src/md_to_doc/gui/main_window.py`
- Create: `src/md_to_doc/gui/pages/placeholder_page.py`
- Create: `src/md_to_doc/gui/widgets/navigation_sidebar.py`
- Create: `src/md_to_doc/gui/widgets/status_bar.py`
- Modify: `tests/gui/test_main_window.py`

- [ ] **Step 1: 写失败测试，验证主窗口包含 6 个导航项**

Append to `tests/gui/test_main_window.py`:

```python
from src.md_to_doc.gui.main_window import MainWindow


def test_main_window_shows_expected_navigation_items(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)
    labels = window.navigation_labels()
    assert labels == [
        "环境检查",
        "转换工作台",
        "批量进度",
        "历史记录",
        "设置",
        "帮助",
    ]
```

- [ ] **Step 2: 运行测试，确认失败**

Run:

```powershell
pytest tests/gui/test_main_window.py::test_main_window_shows_expected_navigation_items -v
```

Expected:

- FAIL
- 报错 `MainWindow` 不存在或 `navigation_labels` 缺失

- [ ] **Step 3: 实现最小主窗口与导航**

Create `src/md_to_doc/gui/widgets/navigation_sidebar.py`:

```python
from PySide6.QtWidgets import QListWidget


class NavigationSidebar(QListWidget):
    ITEMS = ["环境检查", "转换工作台", "批量进度", "历史记录", "设置", "帮助"]
```

Create `src/md_to_doc/gui/main_window.py`:

```python
from PySide6.QtWidgets import QMainWindow


class MainWindow(QMainWindow):
    def navigation_labels(self) -> list[str]:
        return ["环境检查", "转换工作台", "批量进度", "历史记录", "设置", "帮助"]
```

- [ ] **Step 4: 运行测试，确认通过**

Run:

```powershell
pytest tests/gui/test_main_window.py::test_main_window_shows_expected_navigation_items -v
```

Expected:

- PASS

- [ ] **Step 5: 提交**

Run:

```powershell
git add src/md_to_doc/gui/main_window.py src/md_to_doc/gui/pages/placeholder_page.py src/md_to_doc/gui/widgets/navigation_sidebar.py src/md_to_doc/gui/widgets/status_bar.py tests/gui/test_main_window.py
git commit -m "feat: add gui shell navigation"
```

## Task 4: 接通环境检查页与检查服务

**Files:**
- Create: `src/md_to_doc/gui/services/process_runner.py`
- Create: `src/md_to_doc/gui/services/check_service.py`
- Create: `src/md_to_doc/gui/pages/environment_page.py`
- Create: `src/md_to_doc/gui/widgets/status_card.py`
- Create: `src/md_to_doc/gui/widgets/page_header.py`
- Create: `tests/gui/test_check_service.py`

- [ ] **Step 1: 写失败测试，验证环境检查服务能消费 CLI 输出**

Create `tests/gui/test_check_service.py`:

```python
from src.md_to_doc.gui.services.check_service import parse_check_line


def test_parse_check_line_maps_ok_result_to_success_status():
    item = parse_check_line("pandoc: OK - E:\\tools\\pandoc.exe")
    assert item.key == "pandoc"
    assert item.status == "success"
```

- [ ] **Step 2: 运行测试，确认失败**

Run:

```powershell
pytest tests/gui/test_check_service.py::test_parse_check_line_maps_ok_result_to_success_status -v
```

Expected:

- FAIL

- [ ] **Step 3: 实现检查结果解析与服务骨架**

Create `src/md_to_doc/gui/services/check_service.py`:

```python
from dataclasses import dataclass


@dataclass(slots=True)
class CheckItemViewModel:
    key: str
    status: str
    detail: str


def parse_check_line(line: str) -> CheckItemViewModel:
    key, rest = line.split(":", maxsplit=1)
    status = "success" if "OK -" in rest else "failed"
    return CheckItemViewModel(key=key.strip(), status=status, detail=rest.strip())
```

- [ ] **Step 4: 将环境检查页接到静态服务数据**

目标：

- 页面包含 5 张状态卡片
- 支持 `执行环境检查` 按钮
- 支持日志区追加输出
- 支持诊断详情显示路径与版本信息

- [ ] **Step 5: 运行测试，确认通过**

Run:

```powershell
pytest tests/gui/test_check_service.py -v
```

Expected:

- PASS

- [ ] **Step 6: 手工验证环境检查页**

Run:

```powershell
python -c "from src.md_to_doc.gui.app import build_application; from src.md_to_doc.gui.main_window import MainWindow; app = build_application([]); win = MainWindow(); win.show(); app.exec()"
```

Expected:

- 可以打开 GUI
- 环境检查页可见
- 按钮存在

- [ ] **Step 7: 提交**

Run:

```powershell
git add src/md_to_doc/gui/services/process_runner.py src/md_to_doc/gui/services/check_service.py src/md_to_doc/gui/pages/environment_page.py src/md_to_doc/gui/widgets/status_card.py src/md_to_doc/gui/widgets/page_header.py tests/gui/test_check_service.py
git commit -m "feat: wire environment check page"
```

## Task 5: 实现转换工作台页、路径选择与本地校验

**Files:**
- Create: `src/md_to_doc/gui/pages/workspace_page.py`
- Create: `src/md_to_doc/gui/widgets/path_picker_field.py`
- Create: `src/md_to_doc/gui/widgets/option_panel.py`
- Modify: `src/md_to_doc/gui/models.py`
- Create: `tests/gui/test_workspace_page.py`

- [ ] **Step 1: 写失败测试，验证必填参数缺失时开始按钮禁用**

Create `tests/gui/test_workspace_page.py`:

```python
from src.md_to_doc.gui.pages.workspace_page import WorkspacePage


def test_workspace_page_disables_start_when_required_fields_missing(qtbot):
    page = WorkspacePage()
    qtbot.addWidget(page)
    assert page.start_button.isEnabled() is False
```

- [ ] **Step 2: 运行测试，确认失败**

Run:

```powershell
pytest tests/gui/test_workspace_page.py::test_workspace_page_disables_start_when_required_fields_missing -v
```

Expected:

- FAIL

- [ ] **Step 3: 实现工作台页最小表单**

要求：

- 模式切换：单文件转换 / 批量目录转换
- 4 个路径字段
- 3 个高级参数勾选项
- `开始转换`、`打开输出目录`、`清空表单`

最小校验规则：

- 源路径不能为空
- 模板路径不能为空
- 输出目录不能为空

- [ ] **Step 4: 增加路径字段行为测试**

Append to `tests/gui/test_workspace_page.py`:

```python
def test_workspace_page_enables_start_when_required_fields_present(qtbot):
    page = WorkspacePage()
    qtbot.addWidget(page)
    page.set_source_path("E:/docs/demo.md")
    page.set_template_path("E:/tpl/template.docx")
    page.set_output_path("E:/out")
    assert page.start_button.isEnabled() is True
```

- [ ] **Step 5: 运行测试，确认通过**

Run:

```powershell
pytest tests/gui/test_workspace_page.py -v
```

Expected:

- PASS

- [ ] **Step 6: 提交**

Run:

```powershell
git add src/md_to_doc/gui/pages/workspace_page.py src/md_to_doc/gui/widgets/path_picker_field.py src/md_to_doc/gui/widgets/option_panel.py src/md_to_doc/gui/models.py tests/gui/test_workspace_page.py
git commit -m "feat: add workspace form and validation"
```

## Task 6: 实现转换服务与批量进度页

**Files:**
- Create: `src/md_to_doc/gui/services/conversion_service.py`
- Create: `src/md_to_doc/gui/pages/progress_page.py`
- Create: `src/md_to_doc/gui/widgets/task_summary_panel.py`
- Create: `src/md_to_doc/gui/widgets/task_table.py`
- Create: `src/md_to_doc/gui/widgets/log_viewer.py`
- Create: `tests/gui/test_conversion_service.py`
- Create: `tests/gui/test_progress_page.py`

- [ ] **Step 1: 写失败测试，验证转换输出能驱动任务状态**

Create `tests/gui/test_conversion_service.py`:

```python
from src.md_to_doc.gui.services.conversion_service import parse_conversion_line


def test_parse_conversion_line_marks_successful_file():
    item = parse_conversion_line("demo.md | convert | ok | E:\\out\\demo.docx")
    assert item.file_name == "demo.md"
    assert item.status == "success"
```

- [ ] **Step 2: 写失败测试，验证进度页可展示日志**

Create `tests/gui/test_progress_page.py`:

```python
from src.md_to_doc.gui.pages.progress_page import ProgressPage


def test_progress_page_appends_logs(qtbot):
    page = ProgressPage()
    qtbot.addWidget(page)
    page.append_log("INFO test")
    assert "INFO test" in page.log_text()
```

- [ ] **Step 3: 运行测试，确认失败**

Run:

```powershell
pytest tests/gui/test_conversion_service.py tests/gui/test_progress_page.py -v
```

Expected:

- FAIL

- [ ] **Step 4: 实现转换状态解析与进度页**

Create `src/md_to_doc/gui/services/conversion_service.py`:

```python
from dataclasses import dataclass


@dataclass(slots=True)
class FileStatusUpdate:
    file_name: str
    status: str
    message: str


def parse_conversion_line(line: str) -> FileStatusUpdate:
    file_name, stage, status, message = [part.strip() for part in line.split("|", maxsplit=3)]
    ui_status = "success" if status == "ok" else "failed"
    return FileStatusUpdate(file_name=file_name, status=ui_status, message=message)
```

进度页要求：

- 顶部摘要
- 文件列表
- 底部日志区
- 按钮：打开输出目录、重试失败项、取消任务

- [ ] **Step 5: 运行测试，确认通过**

Run:

```powershell
pytest tests/gui/test_conversion_service.py tests/gui/test_progress_page.py -v
```

Expected:

- PASS

- [ ] **Step 6: 提交**

Run:

```powershell
git add src/md_to_doc/gui/services/conversion_service.py src/md_to_doc/gui/pages/progress_page.py src/md_to_doc/gui/widgets/task_summary_panel.py src/md_to_doc/gui/widgets/task_table.py src/md_to_doc/gui/widgets/log_viewer.py tests/gui/test_conversion_service.py tests/gui/test_progress_page.py
git commit -m "feat: add conversion progress tracking ui"
```

## Task 7: 将工作台、进度页和真实 CLI 子进程串起来

**Files:**
- Modify: `src/md_to_doc/gui/main_window.py`
- Modify: `src/md_to_doc/gui/app_state.py`
- Modify: `src/md_to_doc/gui/services/process_runner.py`
- Modify: `src/md_to_doc/gui/services/check_service.py`
- Modify: `src/md_to_doc/gui/services/conversion_service.py`
- Modify: `tests/gui/test_main_window.py`

- [ ] **Step 1: 写失败测试，验证开始转换后跳转到进度页**

Append to `tests/gui/test_main_window.py`:

```python
def test_main_window_switches_to_progress_after_start(qtbot, monkeypatch):
    window = MainWindow()
    qtbot.addWidget(window)
    monkeypatch.setattr(window, "_start_conversion", lambda: None)
    window.show_progress_page()
    assert window.current_page_name() == "批量进度"
```

- [ ] **Step 2: 运行测试，确认失败**

Run:

```powershell
pytest tests/gui/test_main_window.py::test_main_window_switches_to_progress_after_start -v
```

Expected:

- FAIL

- [ ] **Step 3: 接真实命令行**

要求：

- 环境检查服务调用：

```powershell
python main.py check --template <path> --config <path>
```

- 转换服务调用：

```powershell
python main.py convert --input <path> --template <path> --output <path> [--config ...] [--recursive] [--keep-intermediate] [--disable-word-postprocess]
```

- 服务层必须：
  - 读取 stdout/stderr
  - 将日志写入日志区
  - 解析少量稳定状态
  - 任务结束后更新最终状态

- [ ] **Step 4: 运行测试，确认通过**

Run:

```powershell
pytest tests/gui/test_main_window.py -v
```

Expected:

- PASS

- [ ] **Step 5: 手工联调 GUI 主流程**

Run:

```powershell
python -c "from src.md_to_doc.gui.app import build_application; from src.md_to_doc.gui.main_window import MainWindow; app = build_application([]); win = MainWindow(); win.show(); app.exec()"
```

Manual checklist:

- 环境检查可触发真实 `check`
- 工作台可填写路径
- 点击开始转换后切到进度页
- 进度页可看到实时日志
- 任务结束后状态更新

- [ ] **Step 6: 提交**

Run:

```powershell
git add src/md_to_doc/gui/main_window.py src/md_to_doc/gui/app_state.py src/md_to_doc/gui/services/process_runner.py src/md_to_doc/gui/services/check_service.py src/md_to_doc/gui/services/conversion_service.py tests/gui/test_main_window.py
git commit -m "feat: wire gui to cli subprocess flow"
```

## Task 8: 完成打开输出目录、取消任务、重试失败项

**Files:**
- Create: `src/md_to_doc/gui/services/path_actions.py`
- Modify: `src/md_to_doc/gui/pages/progress_page.py`
- Modify: `src/md_to_doc/gui/pages/workspace_page.py`
- Modify: `tests/gui/test_progress_page.py`

- [ ] **Step 1: 写失败测试，验证进度页取消任务按钮会触发服务**

Append to `tests/gui/test_progress_page.py`:

```python
def test_progress_page_cancel_button_invokes_callback(qtbot):
    called = {"value": False}

    page = ProgressPage(on_cancel=lambda: called.__setitem__("value", True))
    qtbot.addWidget(page)
    page.cancel_button.click()
    assert called["value"] is True
```

- [ ] **Step 2: 运行测试，确认失败**

Run:

```powershell
pytest tests/gui/test_progress_page.py::test_progress_page_cancel_button_invokes_callback -v
```

Expected:

- FAIL

- [ ] **Step 3: 实现路径打开与任务控制**

要求：

- `打开输出目录` 使用 Windows Shell 打开目录
- `取消任务` 终止当前 `QProcess`
- `重试失败项` 至少复用上一次任务参数重新执行整批任务

第一版约束：

- 不做精确的“仅重试单个失败文件”
- 先做“以原参数重跑当前任务”

- [ ] **Step 4: 运行测试，确认通过**

Run:

```powershell
pytest tests/gui/test_progress_page.py -v
```

Expected:

- PASS

- [ ] **Step 5: 手工验证任务控制**

Manual checklist:

- 可打开输出目录
- 运行中可取消任务
- 任务取消后状态更新为 `已取消`
- 可点击 `重试失败项` 重新拉起转换

- [ ] **Step 6: 提交**

Run:

```powershell
git add src/md_to_doc/gui/services/path_actions.py src/md_to_doc/gui/pages/progress_page.py src/md_to_doc/gui/pages/workspace_page.py tests/gui/test_progress_page.py
git commit -m "feat: add gui task actions"
```

## Task 9: 视觉收口、主题样式与中文文案统一

**Files:**
- Create: `src/md_to_doc/gui/resources/theme.py`
- Modify: `src/md_to_doc/gui/main_window.py`
- Modify: `src/md_to_doc/gui/pages/environment_page.py`
- Modify: `src/md_to_doc/gui/pages/workspace_page.py`
- Modify: `src/md_to_doc/gui/pages/progress_page.py`
- Modify: `src/md_to_doc/gui/widgets/*.py`

- [ ] **Step 1: 写失败测试，验证主窗口标题为中文产品名**

Append to `tests/gui/test_main_window.py`:

```python
def test_main_window_title_uses_product_name(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)
    assert window.windowTitle() == "Markdown 转 Word 工具"
```

- [ ] **Step 2: 运行测试，确认失败**

Run:

```powershell
pytest tests/gui/test_main_window.py::test_main_window_title_uses_product_name -v
```

Expected:

- FAIL

- [ ] **Step 3: 应用主题与中文文案**

要求：

- 页面标题统一中文
- 去掉无意义英文占位词
- 状态色统一
- 卡片、按钮、日志区、导航与状态栏视觉风格靠近设计稿
- 保持轻主题、桌面工具感、克制配色

- [ ] **Step 4: 运行相关测试**

Run:

```powershell
pytest tests/gui/test_main_window.py tests/gui/test_workspace_page.py tests/gui/test_progress_page.py -v
```

Expected:

- PASS

- [ ] **Step 5: 提交**

Run:

```powershell
git add src/md_to_doc/gui/resources/theme.py src/md_to_doc/gui/main_window.py src/md_to_doc/gui/pages/environment_page.py src/md_to_doc/gui/pages/workspace_page.py src/md_to_doc/gui/pages/progress_page.py src/md_to_doc/gui/widgets
git commit -m "style: align gui visuals with approved desktop design"
```

## Task 10: 文档、启动方式与最终验证

**Files:**
- Modify: `README.md`
- Modify: `src/md_to_doc/gui/app.py`

- [ ] **Step 1: 补 GUI 启动说明**

Update `README.md`:

- 新增 `PySide6` 安装说明
- 新增 GUI 启动命令
- 新增 GUI 已支持能力
- 明确第一版未支持内容

推荐启动命令：

```powershell
python -m src.md_to_doc.gui.app
```

- [ ] **Step 2: 跑 GUI 测试集**

Run:

```powershell
pytest tests/gui/test_models.py tests/gui/test_log_parser.py tests/gui/test_check_service.py tests/gui/test_workspace_page.py tests/gui/test_conversion_service.py tests/gui/test_progress_page.py tests/gui/test_main_window.py -v
```

Expected:

- PASS

- [ ] **Step 3: 跑现有核心 CLI 回归**

Run:

```powershell
pytest tests/test_main.py tests/test_preprocessor.py tests/test_pandoc_converter.py tests/test_environment.py tests/test_reporter.py tests/test_scanner.py tests/test_word_postprocess.py -v
```

Expected:

- PASS

- [ ] **Step 4: 做一次真实手工验收**

Manual checklist:

- 打开 GUI
- 执行环境检查
- 做一次单文件转换
- 做一次批量目录转换
- 查看实时日志
- 打开输出目录
- 取消一次运行中的任务

- [ ] **Step 5: 提交**

Run:

```powershell
git add README.md src/md_to_doc/gui/app.py
git commit -m "docs: add gui startup and verification notes"
```

## 执行前注意事项

1. 当前计划默认继续复用 `main.py check` 与 `main.py convert`
2. 第一版解析 CLI 输出时只解析稳定模式，所有原始日志都必须完整保留
3. `历史记录`、`设置`、`帮助` 只做占位，不要在实现阶段擅自扩 scope
4. 取消任务与重试失败项先做最小闭环，不做复杂任务编排
5. 每个任务执行完成后必须先跑对应测试，再提交

## 本地审查结论

由于当前会话约束，不启用 plan reviewer 子代理。本计划已按已确认 spec 做本地审查，范围与边界保持一致，未引入额外功能。
