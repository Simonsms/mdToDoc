# feature/gui 进度交接文档

## 1. 当前结论

`feature/gui` 当前已经不是“GUI 骨架”阶段，而是“可用于真实验收的桌面版”阶段。

本轮完成后，GUI 已覆盖以下真实链路：

- 环境检查走真实环境结果，不再展示静态假数据
- 工作台支持拖拽、浏览按钮、真实路径校验和真实 CLI 转换请求
- 批量进度页支持流式日志、逐文件状态更新、目录任务预填队列
- 目录转换支持保留源目录结构输出
- 递归扫描会过滤 `.tmp` 目录
- 左侧导航改为静态按钮，避免滚动条问题
- 历史记录 / 设置 / 帮助 三页已落到可交付的极简版本

## 2. 当前分支与边界

- 当前分支：`feature/gui`
- 本文面向当前功能提交后的继续开发

仍需注意的无关工作区内容：

- `README.md`
- `md/` 下若干删除项
- `src/md_to_doc.egg-info/`
- `doc/`

继续开发时，不要把这些无关内容混进 GUI 提交。

## 3. 已完成的真实功能

### 3.1 环境检查

- [`environment_page.py`](E:/md_doc/src/md_to_doc/gui/pages/environment_page.py)
- [`check_service.py`](E:/md_doc/src/md_to_doc/gui/services/check_service.py)

当前行为：

- 真实调用 `src.md_to_doc.environment.run_checks()`
- 默认检查模板：`docTemplate/template.docx`
- 默认检查配置：`config/mapping.yaml`
- 页面卡片和日志都基于真实检查结果渲染

### 3.2 转换工作台

- [`workspace_page.py`](E:/md_doc/src/md_to_doc/gui/pages/workspace_page.py)
- [`path_picker_field.py`](E:/md_doc/src/md_to_doc/gui/widgets/path_picker_field.py)
- [`option_panel.py`](E:/md_doc/src/md_to_doc/gui/widgets/option_panel.py)

当前行为：

- 源路径、模板、输出目录、配置文件都可通过 `QFileDialog` 选择
- 拖拽文件到工作区会直接写入源路径
- 单文件/目录模式切换有效
- 设置页保存的默认模板、输出目录、配置和选项会自动回填到工作台
- 历史页可以把历史任务参数重新回填到工作台

### 3.3 批量进度与真实转换

- [`progress_page.py`](E:/md_doc/src/md_to_doc/gui/pages/progress_page.py)
- [`conversion_service.py`](E:/md_doc/src/md_to_doc/gui/services/conversion_service.py)
- [`process_runner.py`](E:/md_doc/src/md_to_doc/gui/services/process_runner.py)
- [`task_summary_panel.py`](E:/md_doc/src/md_to_doc/gui/widgets/task_summary_panel.py)
- [`task_table.py`](E:/md_doc/src/md_to_doc/gui/widgets/task_table.py)
- [`log_viewer.py`](E:/md_doc/src/md_to_doc/gui/widgets/log_viewer.py)

当前行为：

1. 工作台发出 `ConversionRequest`
2. 主窗口切到批量进度页
3. 先扫描输入并预填 `pending` 文件队列
4. 用 `python -u main.py convert ...` 启动真实 CLI
5. stdout/stderr 流式写入日志区
6. 稳定格式日志逐项刷新文件状态，而不是等全部完成后一起刷新
7. 支持打开输出目录、取消任务、按最近一次请求整批重试

### 3.4 目录转换增强

- [`main.py`](E:/md_doc/main.py)
- [`scanner.py`](E:/md_doc/src/md_to_doc/scanner.py)
- [`paths.py`](E:/md_doc/src/md_to_doc/paths.py)
- [`models.py`](E:/md_doc/src/md_to_doc/models.py)

当前行为：

- 目录转换时保留源目录层级输出 docx
- 递归扫描时过滤 `.tmp` 目录
- 文件级状态会随着日志逐项更新

### 3.5 历史记录 / 设置 / 帮助

- [`history_page.py`](E:/md_doc/src/md_to_doc/gui/pages/history_page.py)
- [`settings_page.py`](E:/md_doc/src/md_to_doc/gui/pages/settings_page.py)
- [`help_page.py`](E:/md_doc/src/md_to_doc/gui/pages/help_page.py)
- [`history_store.py`](E:/md_doc/src/md_to_doc/gui/services/history_store.py)
- [`settings_store.py`](E:/md_doc/src/md_to_doc/gui/services/settings_store.py)

当前行为：

- 历史记录展示最近任务
- 支持“打开输出目录”“重新填回工作台”
- 设置支持保存默认模板、默认输出目录、默认配置和默认选项
- 帮助页提供最关键的 GUI/CLI 验收说明
- 默认历史加载会过滤 `pytest` 临时记录，避免测试污染真实历史显示

## 4. 当前未完成内容

以下内容仍未做，不要误判为本分支已经收口：

- 失败项精确重试
  - 当前仍是按最近一次请求整批重跑
- 更细粒度统计
  - 如单文件耗时、总耗时、更多阶段态
- 高保真视觉收口
  - 当前可用，但距离图片标准仍有视觉差距
- 打包分发
  - 还没有 `.exe` 打包和安装形态

## 5. 当前验证结果

本轮实际执行并通过：

### 5.1 GUI 回归

```powershell
E:\md_doc\.venv\Scripts\python.exe -m pytest tests/gui -v
```

真实结果：

- `58 passed`

### 5.2 主线 CLI + GUI 回归

```powershell
E:\md_doc\.venv\Scripts\python.exe -m pytest tests/test_main.py tests/test_scanner.py tests/gui -v
```

真实结果：

- `73 passed`

### 5.3 历史记录污染回归

```powershell
E:\md_doc\.venv\Scripts\python.exe -m pytest tests/gui/test_history_store.py tests/gui/test_main_window.py -v
```

真实结果：

- `19 passed`

## 6. 建议下一步

如果继续沿当前分支推进，建议优先做这两类工作：

1. 视觉收口
   - [`theme.py`](E:/md_doc/src/md_to_doc/gui/resources/theme.py)
   - [`main_window.py`](E:/md_doc/src/md_to_doc/gui/main_window.py)
   - [`workspace_page.py`](E:/md_doc/src/md_to_doc/gui/pages/workspace_page.py)
   - [`progress_page.py`](E:/md_doc/src/md_to_doc/gui/pages/progress_page.py)
2. 细节补强
   - 失败项精确重试
   - 历史记录筛选/清理动作
   - 任务摘要中的更多指标

## 7. 一句话交接

`feature/gui` 当前已经具备真实可验收的桌面转换主链，后续重点应从“补假功能”转向“做视觉收口和交互细节补强”。 
