# feature/gui 进度交接文档

## 1. 当前目标

当前工作目标是继续完成 `feature/gui` 分支上的桌面 GUI 开发。

本轮已经完成 GUI `转换工作台` 第一阶段的设计与实现计划沉淀，还没有开始真正编码 `WorkspacePage`。

## 2. 当前 Git 状态

### 2.1 当前分支

- 当前分支：`feature/gui`
- 当前 HEAD：`66bedd3` `docs: add gui workspace page implementation plan`

### 2.2 相关提交

- `66bedd3` `docs: add gui workspace page implementation plan`
- `8a0586a` `docs: add gui workspace page design`
- `0cfb9d9` `refine env-check page contract and log reset timing`
- `62e8dfc` `fix: stabilize environment check page service contract`
- `dd5ad5e` `feat: wire environment check page`

### 2.3 需要知道的分支差异

- `master` 上还有一个当前未并入 `feature/gui` 的转换链路修复提交：
  - `ceeae8b` `fix: preserve batch convert output structure`
- 如果后续 GUI 需要直接依赖最新的批量转换行为，应考虑把 `master` 的该提交合入 `feature/gui`

## 3. 已完成内容

### 3.1 已有 GUI 骨架

当前已存在这些 GUI 文件：

- [`app.py`](E:/md_doc/src/md_to_doc/gui/app.py)
- [`main_window.py`](E:/md_doc/src/md_to_doc/gui/main_window.py)
- [`environment_page.py`](E:/md_doc/src/md_to_doc/gui/pages/environment_page.py)
- [`navigation_sidebar.py`](E:/md_doc/src/md_to_doc/gui/widgets/navigation_sidebar.py)
- [`status_bar.py`](E:/md_doc/src/md_to_doc/gui/widgets/status_bar.py)
- [`check_service.py`](E:/md_doc/src/md_to_doc/gui/services/check_service.py)
- [`models.py`](E:/md_doc/src/md_to_doc/gui/models.py)
- [`log_parser.py`](E:/md_doc/src/md_to_doc/gui/services/log_parser.py)

当前真实状态：

- GUI 应用入口已存在
- 主窗口与导航侧栏已存在
- 环境检查页已接通静态服务契约和测试
- `ConversionRequest` 模型已存在
- `转换工作台` 页面尚未实现
- `批量进度` 页面尚未实现

### 3.2 已写好的设计文档

- GUI 总体设计：
  - [`2026-04-10-gui-desktop-design.md`](E:/md_doc/docs/superpowers/specs/2026-04-10-gui-desktop-design.md)
- `转换工作台` 子设计：
  - [`2026-04-10-gui-workspace-page-design.md`](E:/md_doc/docs/superpowers/specs/2026-04-10-gui-workspace-page-design.md)

### 3.3 已写好的实现计划

- GUI 总体计划：
  - [`2026-04-10-gui-desktop-implementation-plan.md`](E:/md_doc/docs/superpowers/plans/2026-04-10-gui-desktop-implementation-plan.md)
- `转换工作台` 分阶段执行计划：
  - [`2026-04-10-gui-workspace-page-implementation-plan.md`](E:/md_doc/docs/superpowers/plans/2026-04-10-gui-workspace-page-implementation-plan.md)

## 4. 下一步应该做什么

新窗口中建议直接从这份分计划开始执行：

- [`2026-04-10-gui-workspace-page-implementation-plan.md`](E:/md_doc/docs/superpowers/plans/2026-04-10-gui-workspace-page-implementation-plan.md)

推荐执行顺序：

1. Task 1：建立 `WorkspacePage` 测试骨架
2. Task 2：实现 `PathPickerField` 和 `OptionPanel`
3. Task 3：实现 `WorkspacePage` 表单、轻量校验和 `ConversionRequest` 发出
4. Task 4：把 `WorkspacePage` 接到 `MainWindow` 和状态栏
5. Task 5：做 GUI 测试回归和手工冒烟验证

## 5. 当前真实阻塞

### 5.1 GUI 依赖未就绪

我已实际执行：

```powershell
pytest tests/gui -q
```

结果：`未通过`

真实错误：

- `ModuleNotFoundError: No module named 'PySide6'`

结论：

- 当前 Python 环境里没有 `PySide6`
- 现在不能声称 GUI 测试是通过的
- 在开始执行 GUI 计划前，需要先补 GUI 依赖

### 5.2 依赖来源

当前 [`pyproject.toml`](E:/md_doc/pyproject.toml) 中已声明：

- `gui` extra：
  - `PySide6>=6.8`
- `dev` extra：
  - `PySide6>=6.8`
  - `pytest>=8.0`
  - `pytest-qt>=4.4`

## 6. 当前工作区脏状态

当前工作区不是干净的，存在与本次 GUI 设计无直接关系的内容变更：

- 删除：
  - `md/表单引擎性能问题诊断与整改方案.md`
  - `md/表单引擎概要设计.md`
  - `md/表单引擎详细设计说明书.md`
- 未跟踪：
  - `doc/`
  - `md/成熟度V1/`

这些内容是之前 Markdown / DOCX 转换链路工作留下的，不属于这次 GUI 设计文档提交内容。

新窗口继续开发 GUI 时要注意：

- 不要误把这些 `md/` / `doc/` 产物一起提交
- GUI 提交应继续只收 GUI 相关文件

## 7. 新窗口建议起手动作

建议在新窗口里先做这几步：

1. 打开并阅读：
   - [`2026-04-10-gui-workspace-page-design.md`](E:/md_doc/docs/superpowers/specs/2026-04-10-gui-workspace-page-design.md)
   - [`2026-04-10-gui-workspace-page-implementation-plan.md`](E:/md_doc/docs/superpowers/plans/2026-04-10-gui-workspace-page-implementation-plan.md)
2. 先解决 GUI 依赖问题
3. 再按计划从 `tests/gui/test_workspace_page.py` 开始 TDD

## 8. 一句话交接结论

`feature/gui` 当前已经完成环境检查页和转换工作台的 spec/plan 沉淀，下一步不是继续想方案，而是先装好 `PySide6`，再按工作台计划开始写测试和页面实现。 
