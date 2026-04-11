# Changelog

本文档记录 `mdToDoc` 的对外版本变更。

## [1.0.0] - 2026-04-11

### Added

- 新增 Windows 桌面 GUI，覆盖环境检查、转换工作台、批量进度、历史记录、设置、帮助页面
- 新增真实环境检查能力，支持检查 Pandoc、Word COM、Mermaid CLI、模板文件和配置文件
- 新增目录批量转换的保留目录结构输出能力
- 新增历史记录与默认设置本地持久化
- 新增统一发布前测试脚本：`scripts/test_release.ps1`
- 新增最小 GitHub Actions CI 工作流
- 新增 Windows `v*` tag 自动发布工作流，可创建 GitHub Release 并上传便携 zip 包

### Changed

- GUI 工作台从静态壳改为接通真实 CLI 转换链路
- 批量进度页改为流式日志和逐文件异步状态更新
- 递归扫描会过滤 `.tmp` 目录，避免中间文件污染任务列表
- 版本号统一到 `1.0.0`
- 新增 PyInstaller 打包脚本，统一 GUI/CLI Windows 产物构建方式

### Fixed

- 修复目录转换后输出目录未按源目录结构生成的问题
- 修复批量任务文件状态在所有任务完成后才一起刷新的问题
- 修复历史记录被 `pytest` 临时路径污染显示的问题
- 修复左侧导航滚动条和文件队列表格样式混乱问题

### Validation

- `powershell -ExecutionPolicy Bypass -File .\scripts\test_release.ps1`
- `E:\md_doc\.venv\Scripts\python.exe -m pytest -v`
- `powershell -ExecutionPolicy Bypass -File .\scripts\build_release.ps1`

### Known Limitations

- 尚未支持失败项精确重试
- 当前只提供 Windows 便携 zip 包，不提供安装器
- GUI 视觉风格仍有继续精修空间
