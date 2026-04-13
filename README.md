# mdToDoc

Windows 本地 Markdown 转 DOCX 工具。

## 本地运行优先

这个项目当前以仓库本地运行作为主交付方式，便携打包仅保留给内部试用，不再作为首选使用路径。

## 前置条件

- Windows
- Python 3.13+
- Node.js
- Microsoft Word

Pandoc 使用仓库内便携版，Mermaid CLI 依赖本地 `node_modules`。

## 一键准备本地环境

在仓库根目录执行：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\setup_local.ps1
```

这个脚本会完成：

- 创建 `.venv`
- 升级 `pip`
- 安装 `.[dev]`
- 执行 `npm ci`

## 启动 GUI

本地环境准备完成后，执行：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\run_gui.ps1
```

`run_gui.ps1` 会先检查以下内容是否存在，不满足就直接报错并提示先跑初始化脚本：

- `.venv\Scripts\python.exe`
- `node_modules`
- `docTemplate\template.docx`
- `config\mapping.yaml`
- `gui_main.py`

## CLI 用法

环境检查：

```powershell
.\.venv\Scripts\python.exe .\main.py check `
  --template .\docTemplate\template.docx `
  --config .\config\mapping.yaml
```

单文件转换：

```powershell
.\.venv\Scripts\python.exe .\main.py convert `
  --input .\md\表单引擎概要设计.md `
  --template .\docTemplate\template.docx `
  --output .\doc
```

目录转换：

```powershell
.\.venv\Scripts\python.exe .\main.py convert `
  --input .\md `
  --template .\docTemplate\template.docx `
  --output .\doc `
  --recursive
```

说明：

- 目录转换会保留源目录结构输出
- 扫描时会自动跳过 `.tmp` 目录
- 输出目录不是单层平铺，子目录会按源目录结构生成

## 当前 GUI 能力

- 环境检查页
- 转换工作台
- 批量进度页
- 历史记录页
- 设置页
- 帮助页
- 真实 CLI 转换与日志接入
- 逐文件状态更新
- 保留源目录结构输出 DOCX

## 回归验证

完整回归：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\test_release.ps1
```

手动运行 `pytest`：

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

## 发布说明

Release 便携包当前体积较大，因为同时打入了：

- PySide6
- Pandoc
- Mermaid CLI 及其 Node 依赖

因此日常使用和验收，优先使用仓库本地运行版。
