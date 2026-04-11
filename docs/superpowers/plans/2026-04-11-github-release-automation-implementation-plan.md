# GitHub Release Automation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 为 `mdToDoc` 增加 `v*` tag 自动发布到 GitHub Releases 的工作流。

**Architecture:** 使用独立的 GitHub Actions release workflow 响应 `v*` tag。工作流先跑现有发布前测试，再调用现有 Windows 打包脚本生成产物，最后读取仓库内 release notes 创建 GitHub Release 并上传 zip 包。

**Tech Stack:** GitHub Actions, PowerShell, Python 3.13, Node 20, PyInstaller

---

### Task 1: 增加发布 workflow

**Files:**
- Create: `.github/workflows/release.yml`

- [ ] **Step 1: 写 workflow，触发 `v*` tag**
- [ ] **Step 2: 配置 Python/Node 依赖安装**
- [ ] **Step 3: 运行 `scripts/test_release.ps1`**
- [ ] **Step 4: 运行 `scripts/build_release.ps1`**
- [ ] **Step 5: 打包 `dist/mdToDoc/` 为带版本号的 zip**
- [ ] **Step 6: 读取 `docs/release-notes/<tag>-release-notes.md`，缺失时回退自动 notes**
- [ ] **Step 7: 创建 GitHub Release 并上传 zip 资产**

### Task 2: 更新发布文档

**Files:**
- Modify: `CHANGELOG.md`
- Modify: `docs/release-notes/v1.0.0-release-notes.md`

- [ ] **Step 1: 更新 changelog 中发布基础设施描述**
- [ ] **Step 2: 更新 v1.0.0 release notes 中测试结果与已知限制**
- [ ] **Step 3: 明确已提供 Windows 便携打包方案**

### Task 3: 本地验证

**Files:**
- Existing: `scripts/test_release.ps1`
- Existing: `.github/workflows/release.yml`

- [ ] **Step 1: 运行 `powershell -ExecutionPolicy Bypass -File .\scripts\test_release.ps1`**
- [ ] **Step 2: 检查 workflow YAML 内容与 tag 触发规则**
- [ ] **Step 3: 确认工作流引用的 release notes 路径与构建产物路径存在**
