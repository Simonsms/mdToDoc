# Local-First Runbook Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a local setup script, a local GUI launch script, and tighten documentation so the project is operated locally first instead of relying on bulky release bundles.

**Architecture:** Keep the change surface narrow: PowerShell scripts own local environment bootstrapping and GUI startup, while `README.md` becomes the single operator-facing runbook. Tests stay lightweight and assert the scripts and docs advertise the expected commands and guardrails.

**Tech Stack:** PowerShell, Python virtualenv, pip editable install, npm, pytest

---

### Task 1: Add Local-First Documentation Tests

**Files:**
- Create: `tests/test_local_runbook.py`
- Test: `tests/test_local_runbook.py`

- [ ] **Step 1: Write the failing test**

Add tests that require:
- `scripts/setup_local.ps1` to exist and include `.venv`, `pip install -e ".[dev]"`, and `npm ci`
- `scripts/run_gui.ps1` to exist and include `gui_main.py`
- `README.md` to mention both scripts and local-first startup flow

- [ ] **Step 2: Run test to verify it fails**

Run: `.\.venv\Scripts\python.exe -m pytest tests/test_local_runbook.py -q`
Expected: FAIL because the scripts do not exist and README does not mention them

- [ ] **Step 3: Write minimal implementation**

Create the two scripts and update `README.md` until the assertions become true.

- [ ] **Step 4: Run test to verify it passes**

Run: `.\.venv\Scripts\python.exe -m pytest tests/test_local_runbook.py -q`
Expected: PASS

### Task 2: Implement Local Setup Script

**Files:**
- Create: `scripts/setup_local.ps1`
- Modify: `README.md`
- Test: `tests/test_local_runbook.py`

- [ ] **Step 1: Write the script**

Script responsibilities:
- Resolve repo root from script location
- Create `.venv` if missing
- Upgrade pip
- Install `.[dev]`
- Run `npm ci`
- Print the next command to launch GUI

- [ ] **Step 2: Run lightweight verification**

Run: `powershell -ExecutionPolicy Bypass -File .\scripts\setup_local.ps1`
Expected: exits 0 on a prepared machine and leaves `.venv` and `node_modules` usable

### Task 3: Implement Local GUI Launch Script

**Files:**
- Create: `scripts/run_gui.ps1`
- Modify: `README.md`
- Test: `tests/test_local_runbook.py`

- [ ] **Step 1: Write the script**

Script responsibilities:
- Resolve repo root
- Verify `.venv\Scripts\python.exe` exists
- Verify key local dependencies exist (`node_modules`, template, config)
- Launch `gui_main.py` with the repo virtualenv Python
- Fail fast with actionable messages if setup is incomplete

- [ ] **Step 2: Run lightweight verification**

Run: `powershell -ExecutionPolicy Bypass -File .\scripts\run_gui.ps1`
Expected: GUI process starts when local setup exists

### Task 4: Rewrite README as Local-First Runbook

**Files:**
- Modify: `README.md`
- Test: `tests/test_local_runbook.py`

- [ ] **Step 1: Tighten the operator guide**

Rewrite the README to:
- Lead with local-first setup and startup commands
- Keep release packaging as secondary/optional
- Document that output preserves source subdirectory structure for directory conversions
- Keep verification commands concise and real

- [ ] **Step 2: Run broader regression**

Run: `powershell -ExecutionPolicy Bypass -File .\scripts\test_release.ps1`
Expected: full suite passes
