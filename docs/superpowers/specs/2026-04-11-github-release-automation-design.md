# GitHub Release Automation Design

**日期：** 2026-04-11

## 目标

为 `mdToDoc` 增加统一的 GitHub Release 发布链路。以后通过推送 `v*` tag，例如 `v1.0.0`，自动完成测试、Windows 打包、创建 GitHub Release 和上传发布资产。

## 边界

- 只覆盖 Windows 发布
- 只发布便携 zip 包，不做安装器
- 版本号仍由仓库文件手工维护，不在工作流中自动改版本
- Release Notes 优先读取仓库内 `docs/release-notes/<tag>-release-notes.md`

## 方案

采用单独的 GitHub Actions workflow，触发条件为推送 `v*` tag。

工作流顺序：

1. 检出代码
2. 安装 Python 3.13 和 Node 20
3. 安装 Node 与 Python 依赖
4. 执行 `scripts/test_release.ps1`
5. 执行 `scripts/build_release.ps1`
6. 将 `dist/mdToDoc/` 打成 `mdToDoc-windows-x64-<tag>.zip`
7. 从仓库中的发布说明文件提取 Release body
8. 创建 GitHub Release 并上传 zip 资产

## 关键约束

- Release workflow 必须在打包前先跑测试
- 构建失败时不能创建 Release
- 发布资产文件名必须带 tag，避免重复覆盖
- 缺少对应 release notes 文件时，回退到 GitHub 自动生成 notes

## 验证方式

- 本地执行 `powershell -ExecutionPolicy Bypass -File .\scripts\test_release.ps1`
- 检查 workflow YAML 语法与触发规则
- 推送 `v*` tag 后，确认 GitHub Releases 页面出现对应版本并带有 zip 资产
