# Markdown 转 DOCX 高保真工具设计

## 1. 文档目标

本文档用于沉淀 `E:\md_doc` 下 Markdown 转 DOCX 工具的设计方案，目标是在复用现有 Word 模板的前提下，实现技术文档的高保真转换，并保留后续补充规则的扩展空间。

本文档只描述设计，不包含实现代码。

## 2. 已确认前提

### 2.1 输入与模板

- 输入目录：[`md`](E:/md_doc/md)
- 已存在 Markdown 样例：
  - [`表单引擎概要设计.md`](E:/md_doc/md/表单引擎概要设计.md)
  - [`表单引擎详细设计说明书.md`](E:/md_doc/md/表单引擎详细设计说明书.md)
  - [`表单引擎性能问题诊断与整改方案.md`](E:/md_doc/md/表单引擎性能问题诊断与整改方案.md)
- 模板文件：[`template.docx`](E:/md_doc/docTemplate/template.docx)

### 2.2 已验证环境

- `python --version`：`Python 3.13.1`
- Word COM 可用，版本：`16.0`
- `pandoc --version` 当前失败：本机尚未安装 `pandoc`
- 当前工作目录不是 git 仓库，设计文档无法提交到 git

### 2.3 已确认约束

- 目标等级：高保真转换
- 允许依赖本机已安装的 Microsoft Word
- 不要特殊符号
- 生成的架构图使用 Mermaid
- 后续特殊规则继续补充，但优先通过配置承载，不把规则硬编码到主流程

## 3. 设计目标与边界

### 3.1 目标

- 将规范 Markdown 技术文档转换为高保真 DOCX
- 尽量复用 [`template.docx`](E:/md_doc/docTemplate/template.docx) 现有样式、页眉页脚、页码和主题
- 支持标题、正文、列表、表格、代码块、行内代码、超链接、图片、Mermaid 架构图
- 支持目录批量转换
- 支持 Word 收尾以刷新目录、页码、题注和其他域

### 3.2 第一版不做

- 不做 ASCII 架构图自动识别并转换为 Mermaid
- 不做复杂语义改写
- 不做自动推断封面内容
- 不做复杂交叉引用智能补全
- 不做依赖 Office 以外平台的兼容实现

## 4. 技术路线选择

## 4.1 备选路线

1. `Pandoc + reference.docx + Lua filter + Word COM`
2. `Node.js Markdown 解析 + docx 库 + Word COM`
3. `Python Markdown 解析 + python-docx + Word COM`
4. 直接操作 DOCX 的 OOXML

### 4.2 选型结论

选择路线 1：`Pandoc + reference.docx + Lua filter + Word COM`。

原因如下：

- `Pandoc` 对 Markdown 到 DOCX 的结构转换最成熟
- 可直接复用 [`template.docx`](E:/md_doc/docTemplate/template.docx) 作为参考模板
- Lua filter 适合做结构级补偿和样式映射
- Word COM 负责最终域刷新和版面收尾，比手工拼接 OOXML 更稳
- 相比手写 `python-docx` 方案，维护成本更低，边界更清晰

## 5. 模板能力评估

已核对 [`template.docx`](E:/md_doc/docTemplate/template.docx) 内部结构，确认包含以下关键能力：

- `word/styles.xml`
- `word/numbering.xml`
- `word/footer1.xml`
- `word/theme/theme1.xml`
- 图片资源

已识别出的关键样式锚点包括：

- `heading 1` 到 `heading 9`
- `First Paragraph`
- `Body Text`
- `Abstract`
- `Table`
- `Table Caption`
- `Image Caption`
- `TOC Heading`
- `Source Code`
- `Inline Code`
- `header`
- `footer`

结论：模板不是空壳，具备做高保真样式映射的基础。

## 6. 总体架构

### 6.1 架构图

```mermaid
flowchart LR
    A[Markdown 输入] --> B[scanner]
    B --> C[preprocessor]
    C --> D[pandoc_converter]
    D --> E[中间 DOCX]
    E --> F[word_postprocess]
    F --> G[最终 DOCX]
    B --> H[reporter]
    C --> H
    D --> H
    F --> H
```

### 6.2 模块划分

1. `scanner`
   - 扫描输入目录中的 `.md`
   - 建立任务列表
   - 解析相对资源路径

2. `preprocessor`
   - 预处理 Mermaid
   - 执行内容清洗策略
   - 生成 Pandoc 可消费的中间 Markdown

3. `pandoc_converter`
   - 调用 `pandoc`
   - 传入模板和 Lua filter
   - 输出中间 DOCX

4. `word_postprocess`
   - 用 Word COM 打开中间 DOCX
   - 刷新目录、页码、题注和其他域
   - 调整图片、表格和分页

5. `reporter`
   - 输出转换结果
   - 记录成功、失败和警告

6. `rule_config`
   - 集中承载文档级、块级、行内级和后处理规则

### 6.3 数据流

```text
Markdown 文件
  -> scanner 建任务
  -> preprocessor 预处理 Mermaid 和内容规则
  -> pandoc_converter 生成中间 DOCX
  -> word_postprocess 刷新域并做高保真收尾
  -> 输出最终 DOCX
  -> reporter 汇总结果
```

## 7. 核心约束

### 7.1 不要特殊符号

- 工具自身生成的文案不引入 emoji、装饰性图标、花样分隔线和无意义特殊字符
- 自动生成的目录标题、提示文案、题注默认使用普通文本
- 对源 Markdown 中已有特殊符号，第一版默认不主动改写其语义
- 如果后续需要统一清洗源文档中的特殊符号，通过配置规则实现，不在主流程硬编码

### 7.2 Mermaid 作为架构图标准输入

- 架构图统一通过 Markdown 中的 `mermaid` 代码块表达
- 工具在 `pandoc` 之前先渲染 Mermaid，再替换成普通图片引用
- Word 不直接处理 Mermaid 源码
- 第一版不自动把 ASCII 图猜测为 Mermaid

## 8. 映射规则设计

### 8.1 规则分层

规则按以下四层承载，执行优先级从高到低：

1. 文档级规则
2. 块级规则
3. 行内规则
4. 后处理规则

### 8.2 配置文件建议

- [`mapping.yaml`](E:/md_doc/tool/config/mapping.yaml)
- [`document.yaml`](E:/md_doc/tool/config/document.yaml)
- [`content_rules.yaml`](E:/md_doc/tool/config/content_rules.yaml)

### 8.3 建议配置结构

```yaml
document:
  allow_special_symbols: false
  generate_toc: true
  replace_manual_toc: true
  use_first_h1_as_title: true

blocks:
  heading:
    1: { style: "10" }
    2: { style: "20" }
    3: { style: "3" }
    4: { style: "4" }

  paragraph:
    first_after_heading: { style: "FirstParagraph" }
    normal: { style: "a0" }

  code_block:
    style: "SourceCode"

  mermaid:
    enabled: true
    render_before_pandoc: true
    output_format: "png"
    paragraph_style: "Figure"
    caption_style: "ImageCaption"

  table:
    style: "Table"
    caption_style: "TableCaption"

  image:
    paragraph_style: "Figure"
    caption_style: "ImageCaption"

inline:
  code: { style: "InlineCode" }
  hyperlink: { style: "ae" }

post_process:
  update_fields: true
  update_toc: true
  center_images: true
  fit_wide_tables: true
```

### 8.4 当前建议默认映射

- `#`：默认作为文档标题或一级章节，后续按规则细化
- `##`：映射到样式 `20`
- `###`：映射到样式 `3`
- `####`：映射到样式 `4`
- 标题后的首段正文：映射到 `FirstParagraph`
- 普通正文：映射到 `Body Text`，当前样式 ID 为 `a0`
- 代码块：映射到 `SourceCode`
- 行内代码：映射到 `InlineCode`
- 表格题注：映射到 `Table Caption`
- 图片题注：映射到 `Image Caption`

### 8.5 待后续补充的规则点

- `#` 到底视为文档标题还是正文一级标题
- 手工目录是否一律替换成 Word 自动目录
- 引用块使用哪种样式
- Mermaid 图片是否统一加题注
- Mermaid 图片宽度上限
- 一级标题前是否强制分页
- 特殊符号是否做源文清洗

## 9. Mermaid 处理流程

Mermaid 必须在 `pandoc` 之前预处理，流程如下：

```text
Markdown
  -> 识别 mermaid 代码块
  -> 调用 Mermaid CLI 渲染为 png 或 svg
  -> 替换成普通 Markdown 图片引用
  -> 进入 pandoc 转换
```

设计原则：

- Mermaid 渲染与 Word 排版解耦
- Word 只处理图片，不处理 Mermaid 源码
- 优先保证稳定嵌入和版面控制，不追求复杂动画或交互能力

## 10. Word 高保真收尾

Word COM 收尾是交付质量的关键阶段，不是可选优化。

### 10.1 收尾顺序

1. 打开中间 DOCX
2. 刷新目录
3. 更新所有域
4. 处理图片和 Mermaid 图的布局
5. 处理表格宽度和跨页策略
6. 处理标题分页和孤行控制
7. 保存最终 DOCX
8. 关闭文档和 Word 进程句柄

### 10.2 收尾内容

- 刷新自动目录
- 刷新页码、题注、交叉引用和其他域
- 居中图片和 Mermaid 图
- 限制图片最大宽度，避免超出版心
- 对超宽表格执行收缩策略
- 必要时控制标题前分页
- 继承模板现有页眉页脚，不重建页眉页脚

## 11. CLI 设计

### 11.1 命令形态

```powershell
python main.py convert `
  --input E:\md_doc\md `
  --template E:\md_doc\docTemplate\template.docx `
  --output E:\md_doc\doc `
  --config E:\md_doc\tool\config\mapping.yaml
```

### 11.2 子命令

1. `convert`
   - 执行实际转换

2. `check`
   - 校验环境、模板、配置和外部依赖

### 11.3 关键参数

- `--input`
- `--template`
- `--output`
- `--config`
- `--temp-dir`
- `--recursive`
- `--clean-temp`
- `--keep-intermediate`
- `--log-level`
- `--fail-on-warning`
- `--disable-word-postprocess`
- `--disable-mermaid`

## 12. 项目目录建议

```text
tool/
  main.py
  requirements.txt
  config/
    mapping.yaml
    document.yaml
    content_rules.yaml
  filters/
    md_to_docx.lua
  src/
    scanner.py
    preprocessor.py
    pandoc_converter.py
    word_postprocess.py
    reporter.py
    models.py
  assets/
    mermaid/
  temp/
  output/
```

## 13. 错误处理

### 13.1 失败分类

1. 环境失败
   - `pandoc` 未安装
   - Word COM 不可用
   - Mermaid CLI 不可用

2. 输入失败
   - Markdown 文件不存在
   - 模板不存在
   - 图片路径失效
   - Mermaid 语法错误

3. 转换失败
   - `pandoc` 退出码非零
   - Lua filter 执行失败
   - 中间 DOCX 未生成

4. 收尾失败
   - Word 打开失败
   - 域刷新失败
   - 保存失败
   - 进程未释放

### 13.2 处理原则

- 单文件模式下，关键失败直接返回失败
- 批量模式下，单文件失败不阻断全量任务
- 所有失败都要落日志，包含文件、阶段、错误信息和中间产物状态

## 14. 验证策略

未验证，不得声称完成。

### 14.1 最小验证集

1. `check` 子命令通过
2. 至少一篇包含表格和代码块的 Markdown 转换成功
3. 至少一篇包含 Mermaid 的 Markdown 转换成功
4. 人工打开生成 DOCX，确认以下项目：
   - 标题样式正确
   - 目录可更新
   - 页脚页码正常
   - 代码块样式正常
   - 表格未明显溢出
   - Mermaid 图可见且版面可接受

### 14.2 当前已知缺口

- 本机尚未安装 `pandoc`
- 尚未确认 Mermaid CLI 安装状态
- 规则文件尚未落地
- 未开始实现代码，因此未进行转换验证

## 15. 实现顺序

### 15.1 里程碑

1. M1：环境校验闭环
2. M2：最小转换闭环
3. M3：Word 高保真收尾
4. M4：Mermaid 支持
5. M5：批量处理和报告

### 15.2 顺序原因

- 没有环境校验，就无法稳定排错
- 没有中间 DOCX，就无法做 Word 收尾
- 没有 Word 收尾，就达不到高保真交付
- Mermaid 是扩展能力，不应阻塞基础闭环
- 批量处理要在单文件稳定后再做

## 16. 交付形态

最终交付至少包含：

- CLI 工具
- 配置文件
- Lua filter
- 使用文档
- 最小验证样例

建议同时提供 [`README.md`](E:/md_doc/README.md)，说明以下内容：

- 依赖安装方法
- `pandoc` 安装要求
- Word 前置条件
- Mermaid 渲染器安装方式
- 命令示例
- 已知限制
- 如何补充规则

## 17. 当前结论

基于现有模板、输入文档形态和本机 Word 环境，采用 `Pandoc + reference.docx + Lua filter + Word COM` 的方案具备可行性，且最符合高保真目标。

当前唯一明确的环境缺口是 `pandoc` 尚未安装。后续进入实现阶段前，应先补齐环境校验和依赖安装。

本文档写入后，下一步应由使用方先审阅设计文档，再决定是否进入实现计划与编码阶段。
