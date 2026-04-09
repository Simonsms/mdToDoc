# mdToDoc

Windows 本地 Markdown 转 DOCX 工具。

## 目标

基于现有 Word 模板，将 Markdown 技术文档转换为高保真 DOCX，并为后续特殊规则扩展保留配置入口。

当前实现包含以下基础链路：

- `check`：检查 `pandoc`、Word COM、Mermaid CLI、模板路径、配置路径
- `convert`：扫描 Markdown，预处理 Mermaid 代码块，组装 Pandoc 命令，并在可用时进入 Word 后处理

## 前置依赖

- Python 3.13+
- Microsoft Word
- `pandoc`
- Mermaid CLI：`mmdc`

当前开发机已验证：

- Word COM 可用
- `pandoc` 未安装
- `mmdc` 未安装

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

## 配置文件

- `config/mapping.yaml`
- `config/document.yaml`
- `config/content_rules.yaml`

规则约束：

- 工具自身不主动生成装饰性特殊符号
- 架构图统一使用 Mermaid 代码块
- 新增特殊规则优先补配置，不先改主流程

## 已知限制

- `pandoc` 未安装前，`convert` 会在 `pandoc` 阶段明确失败
- `mmdc` 未安装前，Mermaid 目前只完成占位预处理，未接真实渲染
- Word COM 后处理目前只有最小入口，尚未接目录刷新、域刷新和版面补偿
- Lua filter 目前还是骨架，尚未实现完整样式映射
