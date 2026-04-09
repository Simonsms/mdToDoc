# Markdown 转 DOCX 工具 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 构建一个可在 Windows 环境下运行的本地 CLI 工具，将 Markdown 技术文档高保真转换为基于 Word 模板的 DOCX，并支持 Mermaid 架构图渲染与 Word 收尾。

**Architecture:** 工具采用分阶段流水线：扫描输入、预处理内容与 Mermaid、调用 Pandoc 生成中间 DOCX，再由 Word COM 完成目录和域刷新等高保真收尾。规则通过 YAML 配置承载，主流程避免硬编码业务文档细节，便于后续继续补特殊规则。

**Tech Stack:** Python 3.13、argparse、PyYAML、pytest、pywin32、Pandoc、Mermaid CLI、Microsoft Word COM

---

## 文件结构

### 仓库根目录

- Create: `README.md`
- Create: `pyproject.toml`
- Create: `.gitignore`
- Create: `main.py`

### 配置与过滤器

- Create: `config/mapping.yaml`
- Create: `config/document.yaml`
- Create: `config/content_rules.yaml`
- Create: `filters/md_to_docx.lua`

### 核心源码

- Create: `src/md_to_doc/__init__.py`
- Create: `src/md_to_doc/cli.py`
- Create: `src/md_to_doc/models.py`
- Create: `src/md_to_doc/scanner.py`
- Create: `src/md_to_doc/preprocessor.py`
- Create: `src/md_to_doc/pandoc_converter.py`
- Create: `src/md_to_doc/word_postprocess.py`
- Create: `src/md_to_doc/reporter.py`
- Create: `src/md_to_doc/environment.py`
- Create: `src/md_to_doc/paths.py`

### 测试

- Create: `tests/test_environment.py`
- Create: `tests/test_scanner.py`
- Create: `tests/test_preprocessor.py`
- Create: `tests/test_pandoc_converter.py`
- Create: `tests/test_reporter.py`
- Create: `tests/conftest.py`
- Create: `tests/fixtures/mermaid_sample.md`
- Create: `tests/fixtures/plain_sample.md`

### 文档

- Existing: `docs/superpowers/specs/2026-04-09-md-to-docx-design.md`
- Existing: `docs/superpowers/plans/2026-04-09-md-to-docx-implementation-plan.md`

## Task 1: 初始化仓库与开发脚手架

**Files:**
- Create: `README.md`
- Create: `pyproject.toml`
- Create: `.gitignore`
- Create: `main.py`
- Create: `src/md_to_doc/__init__.py`
- Create: `src/md_to_doc/cli.py`

- [ ] **Step 1: 初始化 git 仓库并绑定远端**

Run:

```powershell
git init
git remote add origin https://github.com/Simonsms/mdToDoc.git
git remote -v
```

Expected:

- 输出 `origin https://github.com/Simonsms/mdToDoc.git (fetch)`
- 输出 `origin https://github.com/Simonsms/mdToDoc.git (push)`

- [ ] **Step 2: 写一个失败的 CLI 测试**

Create `tests/test_environment.py`:

```python
from src.md_to_doc.cli import build_parser


def test_build_parser_has_convert_and_check():
    parser = build_parser()
    subparsers = [
        action
        for action in parser._actions
        if action.__class__.__name__ == "_SubParsersAction"
    ]
    assert subparsers, "subparsers should exist"
    assert "convert" in subparsers[0].choices
    assert "check" in subparsers[0].choices
```

- [ ] **Step 3: 运行测试，确认失败**

Run:

```powershell
pytest tests/test_environment.py -v
```

Expected:

- FAIL
- 报错 `ModuleNotFoundError` 或 `cannot import name 'build_parser'`

- [ ] **Step 4: 写最小 CLI 脚手架**

Create `src/md_to_doc/cli.py`:

```python
from argparse import ArgumentParser


def build_parser() -> ArgumentParser:
    parser = ArgumentParser(prog="md-to-doc")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("convert")
    subparsers.add_parser("check")
    return parser
```

Create `main.py`:

```python
from src.md_to_doc.cli import build_parser


def main() -> int:
    parser = build_parser()
    parser.parse_args()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

- [ ] **Step 5: 再次运行测试，确认通过**

Run:

```powershell
pytest tests/test_environment.py -v
```

Expected:

- PASS

- [ ] **Step 6: 补充基础工程文件**

Create `pyproject.toml`:

```toml
[build-system]
requires = ["setuptools>=68", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "md-to-doc"
version = "0.1.0"
requires-python = ">=3.13"
dependencies = [
  "PyYAML>=6.0",
  "pywin32>=306",
]

[project.optional-dependencies]
dev = [
  "pytest>=8.0",
]
```

Create `.gitignore`:

```gitignore
__pycache__/
.pytest_cache/
.venv/
build/
dist/
*.pyc
temp/
output/
```

- [ ] **Step 7: 提交一次小步提交**

Run:

```powershell
git add README.md pyproject.toml .gitignore main.py src/md_to_doc/__init__.py src/md_to_doc/cli.py tests/test_environment.py
git commit -m "chore: bootstrap python cli project"
```

## Task 2: 实现环境检查命令

**Files:**
- Create: `src/md_to_doc/environment.py`
- Modify: `src/md_to_doc/cli.py`
- Modify: `main.py`
- Modify: `tests/test_environment.py`

- [ ] **Step 1: 写失败测试，覆盖环境检查结果模型**

Append to `tests/test_environment.py`:

```python
from src.md_to_doc.environment import CheckResult


def test_check_result_marks_success_only_when_all_required_items_pass():
    result = CheckResult(name="pandoc", ok=True, required=True, detail="found")
    assert result.ok is True
    assert result.required is True
```

- [ ] **Step 2: 运行测试，确认失败**

Run:

```powershell
pytest tests/test_environment.py::test_check_result_marks_success_only_when_all_required_items_pass -v
```

Expected:

- FAIL
- 报错 `ModuleNotFoundError: No module named 'src.md_to_doc.environment'`

- [ ] **Step 3: 实现环境检查模块**

Create `src/md_to_doc/environment.py`:

```python
from dataclasses import dataclass
from shutil import which


@dataclass(slots=True)
class CheckResult:
    name: str
    ok: bool
    required: bool
    detail: str


def check_pandoc() -> CheckResult:
    return CheckResult(
        name="pandoc",
        ok=which("pandoc") is not None,
        required=True,
        detail="found" if which("pandoc") else "pandoc not found in PATH",
    )
```

- [ ] **Step 4: 扩展 CLI，支持 `check`**

Modify `main.py`，新增 `check` 分支，调用环境检查函数并打印结果。

Run:

```powershell
python main.py check
```

Expected:

- 输出至少一行 `pandoc`
- 在当前环境中显示失败，因为 `pandoc` 尚未安装

- [ ] **Step 5: 再次运行测试，确认通过**

Run:

```powershell
pytest tests/test_environment.py -v
```

Expected:

- PASS

- [ ] **Step 6: 提交**

Run:

```powershell
git add main.py src/md_to_doc/environment.py src/md_to_doc/cli.py tests/test_environment.py
git commit -m "feat: add environment check command"
```

## Task 3: 实现任务扫描与路径模型

**Files:**
- Create: `src/md_to_doc/models.py`
- Create: `src/md_to_doc/paths.py`
- Create: `src/md_to_doc/scanner.py`
- Create: `tests/test_scanner.py`
- Create: `tests/conftest.py`

- [ ] **Step 1: 写失败测试，覆盖单文件和目录扫描**

Create `tests/test_scanner.py`:

```python
from pathlib import Path

from src.md_to_doc.scanner import scan_inputs


def test_scan_inputs_returns_single_markdown_file(tmp_path: Path):
    md_file = tmp_path / "demo.md"
    md_file.write_text("# demo", encoding="utf-8")
    tasks = scan_inputs(md_file, recursive=False)
    assert len(tasks) == 1
    assert tasks[0].source_path == md_file
```

- [ ] **Step 2: 运行测试，确认失败**

Run:

```powershell
pytest tests/test_scanner.py -v
```

Expected:

- FAIL

- [ ] **Step 3: 实现路径与任务模型**

Create `src/md_to_doc/models.py`:

```python
from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class ConversionTask:
    source_path: Path
    output_path: Path
    temp_dir: Path
```

Create `src/md_to_doc/scanner.py`:

```python
from pathlib import Path

from .models import ConversionTask


def scan_inputs(input_path: Path, recursive: bool) -> list[ConversionTask]:
    candidates = [input_path] if input_path.is_file() else sorted(input_path.rglob("*.md") if recursive else input_path.glob("*.md"))
    return [
        ConversionTask(
            source_path=path,
            output_path=path.with_suffix(".docx"),
            temp_dir=path.parent / ".tmp",
        )
        for path in candidates
    ]
```

- [ ] **Step 4: 再次运行测试，确认通过**

Run:

```powershell
pytest tests/test_scanner.py -v
```

Expected:

- PASS

- [ ] **Step 5: 提交**

Run:

```powershell
git add src/md_to_doc/models.py src/md_to_doc/paths.py src/md_to_doc/scanner.py tests/test_scanner.py tests/conftest.py
git commit -m "feat: add markdown scanning tasks"
```

## Task 4: 实现预处理器，处理 Mermaid 和特殊符号策略

**Files:**
- Create: `src/md_to_doc/preprocessor.py`
- Create: `config/content_rules.yaml`
- Create: `tests/test_preprocessor.py`
- Create: `tests/fixtures/mermaid_sample.md`
- Create: `tests/fixtures/plain_sample.md`

- [ ] **Step 1: 写失败测试，覆盖 Mermaid 替换**

Create `tests/test_preprocessor.py`:

```python
from pathlib import Path

from src.md_to_doc.preprocessor import replace_mermaid_blocks


def test_replace_mermaid_blocks_rewrites_code_fence_to_image_reference(tmp_path: Path):
    md = """```mermaid
flowchart LR
  A --> B
```"""
    rendered = replace_mermaid_blocks(md, tmp_path)
    assert "![mermaid-" in rendered
```

- [ ] **Step 2: 运行测试，确认失败**

Run:

```powershell
pytest tests/test_preprocessor.py -v
```

Expected:

- FAIL

- [ ] **Step 3: 实现最小 Mermaid 预处理逻辑**

Create `src/md_to_doc/preprocessor.py`:

```python
from pathlib import Path
import re


MERMAID_BLOCK = re.compile(r"```mermaid\\n(.*?)\\n```", re.DOTALL)


def replace_mermaid_blocks(markdown_text: str, asset_dir: Path) -> str:
    asset_dir.mkdir(parents=True, exist_ok=True)

    def repl(match: re.Match[str]) -> str:
        image_name = f"mermaid-{abs(hash(match.group(1)))}.png"
        image_path = asset_dir / image_name
        image_path.touch()
        return f"![mermaid-diagram]({image_path.as_posix()})"

    return MERMAID_BLOCK.sub(repl, markdown_text)
```

- [ ] **Step 4: 增加特殊符号策略测试**

Append to `tests/test_preprocessor.py`:

```python
from src.md_to_doc.preprocessor import strip_generated_symbols


def test_strip_generated_symbols_removes_decorative_characters():
    cleaned = strip_generated_symbols("状态 🔴 高危")
    assert "🔴" not in cleaned
```

- [ ] **Step 5: 实现符号清洗函数并让测试通过**

Append to `src/md_to_doc/preprocessor.py`:

```python
DECORATIVE_SYMBOLS = ["🔴", "✅", "⭐"]


def strip_generated_symbols(text: str) -> str:
    for symbol in DECORATIVE_SYMBOLS:
        text = text.replace(symbol, "")
    return text.strip()
```

- [ ] **Step 6: 运行测试，确认通过**

Run:

```powershell
pytest tests/test_preprocessor.py -v
```

Expected:

- PASS

- [ ] **Step 7: 提交**

Run:

```powershell
git add src/md_to_doc/preprocessor.py config/content_rules.yaml tests/test_preprocessor.py tests/fixtures/mermaid_sample.md tests/fixtures/plain_sample.md
git commit -m "feat: add markdown preprocessing rules"
```

## Task 5: 接入 Pandoc 转换与模板映射

**Files:**
- Create: `src/md_to_doc/pandoc_converter.py`
- Create: `filters/md_to_docx.lua`
- Create: `config/mapping.yaml`
- Create: `config/document.yaml`
- Create: `tests/test_pandoc_converter.py`

- [ ] **Step 1: 写失败测试，覆盖 Pandoc 命令组装**

Create `tests/test_pandoc_converter.py`:

```python
from pathlib import Path

from src.md_to_doc.pandoc_converter import build_pandoc_command


def test_build_pandoc_command_contains_reference_doc_and_filter(tmp_path: Path):
    command = build_pandoc_command(
        source_path=tmp_path / "demo.md",
        output_path=tmp_path / "demo.docx",
        template_path=tmp_path / "template.docx",
        filter_path=tmp_path / "filter.lua",
    )
    assert "--reference-doc" in command
    assert "--lua-filter" in command
```

- [ ] **Step 2: 运行测试，确认失败**

Run:

```powershell
pytest tests/test_pandoc_converter.py -v
```

Expected:

- FAIL

- [ ] **Step 3: 实现 Pandoc 命令组装**

Create `src/md_to_doc/pandoc_converter.py`:

```python
from pathlib import Path


def build_pandoc_command(
    source_path: Path,
    output_path: Path,
    template_path: Path,
    filter_path: Path,
) -> list[str]:
    return [
        "pandoc",
        str(source_path),
        "-o",
        str(output_path),
        "--reference-doc",
        str(template_path),
        "--lua-filter",
        str(filter_path),
    ]
```

- [ ] **Step 4: 落默认配置和 Lua filter 骨架**

Create `filters/md_to_docx.lua`:

```lua
function Header(el)
  return el
end
```

Create `config/mapping.yaml` 和 `config/document.yaml`，填入设计文档中的默认映射。

- [ ] **Step 5: 运行测试，确认通过**

Run:

```powershell
pytest tests/test_pandoc_converter.py -v
```

Expected:

- PASS

- [ ] **Step 6: 手工验证当前环境缺口**

Run:

```powershell
python main.py check
```

Expected:

- 显示 `pandoc` 缺失
- 作为实现前依赖缺口被明确暴露

- [ ] **Step 7: 提交**

Run:

```powershell
git add src/md_to_doc/pandoc_converter.py filters/md_to_docx.lua config/mapping.yaml config/document.yaml tests/test_pandoc_converter.py
git commit -m "feat: add pandoc conversion pipeline"
```

## Task 6: 实现 Word COM 高保真收尾

**Files:**
- Create: `src/md_to_doc/word_postprocess.py`
- Modify: `main.py`
- Modify: `src/md_to_doc/cli.py`

- [ ] **Step 1: 写失败测试，覆盖后处理配置对象**

Append to `tests/test_environment.py`:

```python
from src.md_to_doc.word_postprocess import PostProcessOptions


def test_post_process_options_default_to_update_fields():
    options = PostProcessOptions()
    assert options.update_fields is True
```

- [ ] **Step 2: 运行测试，确认失败**

Run:

```powershell
pytest tests/test_environment.py::test_post_process_options_default_to_update_fields -v
```

Expected:

- FAIL

- [ ] **Step 3: 实现最小 Word 后处理入口**

Create `src/md_to_doc/word_postprocess.py`:

```python
from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class PostProcessOptions:
    update_fields: bool = True
    update_toc: bool = True
    center_images: bool = True
    fit_wide_tables: bool = True


def post_process_docx(docx_path: Path, options: PostProcessOptions) -> None:
    if not docx_path.exists():
        raise FileNotFoundError(docx_path)
```

- [ ] **Step 4: 让 `convert` 调用后处理入口**

在 `main.py` 的 `convert` 流程中预留：

- Pandoc 产出中间 DOCX 后
- 调用 `post_process_docx()`

- [ ] **Step 5: 运行测试，确认通过**

Run:

```powershell
pytest tests/test_environment.py::test_post_process_options_default_to_update_fields -v
```

Expected:

- PASS

- [ ] **Step 6: 手工验证 Word COM**

Run:

```powershell
powershell -Command "$word = New-Object -ComObject Word.Application; $word.Version; $word.Quit()"
```

Expected:

- 输出 `16.0` 或实际 Word 版本号

- [ ] **Step 7: 提交**

Run:

```powershell
git add main.py src/md_to_doc/cli.py src/md_to_doc/word_postprocess.py tests/test_environment.py
git commit -m "feat: add word post processing hooks"
```

## Task 7: 串起 convert 流程并生成报告

**Files:**
- Create: `src/md_to_doc/reporter.py`
- Modify: `main.py`
- Modify: `src/md_to_doc/scanner.py`
- Create: `tests/test_reporter.py`

- [ ] **Step 1: 写失败测试，覆盖报告对象**

Create `tests/test_reporter.py`:

```python
from src.md_to_doc.reporter import ReportItem


def test_report_item_preserves_stage_and_message():
    item = ReportItem(file_name="demo.md", stage="pandoc", status="ok", message="done")
    assert item.stage == "pandoc"
    assert item.message == "done"
```

- [ ] **Step 2: 运行测试，确认失败**

Run:

```powershell
pytest tests/test_reporter.py -v
```

Expected:

- FAIL

- [ ] **Step 3: 实现报告结构并接入主流程**

Create `src/md_to_doc/reporter.py`:

```python
from dataclasses import dataclass


@dataclass(slots=True)
class ReportItem:
    file_name: str
    stage: str
    status: str
    message: str
```

主流程要求：

- 每个文件至少记录 `scan`、`preprocess`、`pandoc`、`postprocess`
- 失败时记录原始异常文本
- 批量模式下继续处理后续文件

- [ ] **Step 4: 运行测试，确认通过**

Run:

```powershell
pytest tests/test_reporter.py -v
```

Expected:

- PASS

- [ ] **Step 5: 做一次最小人工联调**

Run:

```powershell
python main.py convert --input E:\md_doc\md\表单引擎概要设计.md --template E:\md_doc\docTemplate\template.docx --output E:\md_doc\doc --keep-intermediate
```

Expected:

- 若 `pandoc` 未安装，则报告明确失败在 `pandoc` 阶段
- 若已安装依赖，则输出 `.docx`

- [ ] **Step 6: 提交**

Run:

```powershell
git add main.py src/md_to_doc/reporter.py tests/test_reporter.py
git commit -m "feat: add conversion reporting flow"
```

## Task 8: 补齐 README 和推送到远端

**Files:**
- Modify: `README.md`

- [ ] **Step 1: 写 README**

README 至少包含：

- 项目目标
- 依赖安装
- `pandoc` 安装要求
- Word 前置条件
- Mermaid CLI 安装方式
- `check` 与 `convert` 示例
- 已知限制
- 规则扩展方式

- [ ] **Step 2: 跑一次最小测试集**

Run:

```powershell
pytest tests/test_environment.py tests/test_scanner.py tests/test_preprocessor.py tests/test_pandoc_converter.py tests/test_reporter.py -v
```

Expected:

- PASS

- [ ] **Step 3: 提交 README**

Run:

```powershell
git add README.md
git commit -m "docs: add usage and setup guide"
```

- [ ] **Step 4: 推送到 GitHub**

Run:

```powershell
git branch -M main
git push -u origin main
```

Expected:

- 远端仓库出现项目文件

## 计划执行前的已知阻塞

1. `pandoc` 当前未安装，这不是推测，已验证
2. Mermaid CLI 安装状态尚未验证
3. Word COM 已验证可用
4. 当前计划基于空仓库启动，历史兼容成本低

## 执行建议

- 优先走 `check -> scanner -> preprocessor -> pandoc -> word_postprocess -> reporter` 的主链路
- 任何新增特殊规则优先落配置文件，不先改主流程
- 在 `pandoc` 未安装前，不要假装转换链路已经可验证
