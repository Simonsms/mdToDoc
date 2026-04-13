from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parent.parent


def test_setup_local_script_bootstraps_python_and_node_tooling():
    script_path = REPO_ROOT / "scripts" / "setup_local.ps1"

    assert script_path.exists()
    script = script_path.read_text(encoding="utf-8")

    assert ".venv" in script
    assert 'pip install -e ".[dev]"' in script
    assert "npm ci" in script


def test_run_gui_script_launches_gui_main_with_local_python():
    script_path = REPO_ROOT / "scripts" / "run_gui.ps1"

    assert script_path.exists()
    script = script_path.read_text(encoding="utf-8")

    assert ".venv\\Scripts\\python.exe" in script
    assert "gui_main.py" in script
    assert "node_modules" in script


def test_readme_promotes_local_first_scripts():
    readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")

    assert "scripts\\setup_local.ps1" in readme
    assert "scripts\\run_gui.ps1" in readme
    assert "本地运行优先" in readme
    assert "保留源目录结构输出" in readme
