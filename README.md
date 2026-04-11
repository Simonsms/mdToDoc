# mdToDoc

Windows 本地 Markdown 转 DOCX 工具。

## 目标

基于现有 Word 模板，将 Markdown 技术文档转换为高保真 DOCX，并为后续特殊规则扩展保留配置入口。

当前实现包含以下基础链路：

- `check`：检查 `pandoc`、Word COM、Mermaid CLI、模板路径、配置路径
- `convert`：扫描 Markdown，预处理 Mermaid 代码块，调用 Pandoc 生成 DOCX，并进入 Word 后处理

## 前置依赖

- Python 3.13+
- Microsoft Word
- 本地 `pandoc`，默认优先从 `tools/pandoc` 查找
- Mermaid CLI：`mmdc`，默认优先从 `node_modules/.bin` 查找

当前开发机已验证：

- Word COM 可用
- 本地 Pandoc 可用：`tools/pandoc/pandoc-3.9.0.2/pandoc.exe`
- 本地 Mermaid CLI 可用：`node_modules/.bin/mmdc.cmd`

## 本地依赖安装

Mermaid CLI 推荐使用 `pnpm` 安装：

```powershell
pnpm install
```

Pandoc 使用仓库内便携版，不依赖全局安装。

## 使用方式

环境检查：

```powershell
python main.py check `
  --template E:\md_doc\docTemplate\template.docx `
  --config E:\md_doc\config\mapping.yaml
```

单文件转换：

```powershell
python main.py convert `
  --input E:\md_doc\md\表单引擎概要设计.md `
  --template E:\md_doc\docTemplate\template.docx `
  --output E:\md_doc\doc `
  --keep-intermediate
```

目录转换：

```powershell
python main.py convert `
  --input E:\md_doc\md `
  --template E:\md_doc\docTemplate\template.docx `
  --output E:\md_doc\doc `
  --recursive `
  --keep-intermediate
```

GUI 启动：

```powershell
E:\md_doc\.venv\Scripts\python.exe -m src.md_to_doc.gui.app
```

如果需要一次性装齐 CLI 和 GUI 开发依赖：

```powershell
E:\md_doc\.venv\Scripts\python.exe -m pip install -e ".[dev]"
```

## GUI 当前能力

- 环境检查页
- 转换工作台
- 异步启动真实 CLI 转换
- 批量进度页日志展示
- 逐文件异步状态更新
- 目录任务预填文件队列
- 保留源目录结构输出 DOCX
- 过滤 `.tmp` 目录扫描
- 历史记录页
- 设置页
- 帮助页
- 打开输出目录
- 取消当前任务
- 以最近一次请求整批重试
- 历史任务参数回填工作台
- 默认模板/输出/配置路径回填工作台

## GUI 当前未完成项

- 失败项精确重试
- 更细的批量进度统计和耗时展示
- 最终高保真视觉收口

## 测试与发布前验证

推荐使用统一脚本执行发布前回归：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\test_release.ps1
```

脚本当前会执行：

- 全量 `pytest`

如果只想手动跑完整项目回归：

```powershell
E:\md_doc\.venv\Scripts\python.exe -m pytest -v
```

## 配置文件

- `config/mapping.yaml`
- `config/document.yaml`
- `config/content_rules.yaml`

样式映射默认使用模板中的样式名，不使用样式 ID。

规则约束：

- 工具自身不主动生成装饰性特殊符号
- 架构图统一使用 Mermaid 代码块
- 新增特殊规则优先补配置，不先改主流程

## 已知限制

- Lua filter 目前还是骨架，尚未实现完整样式映射
- Mermaid 当前已接真实 PNG 渲染，但尺寸、题注和版式规则还没有细化
- Word COM 已接目录和域更新、图片居中、表格自适应，但还没有补页眉页脚、分页控制等细节规则
