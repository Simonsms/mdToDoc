import runpy
from pathlib import Path

import pytest

from src.md_to_doc.gui import app as gui_app


REPO_ROOT = Path(__file__).resolve().parent.parent


def test_gui_launcher_delegates_to_packaged_app_main(monkeypatch):
    launcher_path = REPO_ROOT / "gui_main.py"
    calls: list[list[str] | None] = []

    def fake_main(argv=None):
        calls.append(argv)
        return 0

    monkeypatch.setattr(gui_app, "main", fake_main)

    with pytest.raises(SystemExit) as exc_info:
        runpy.run_path(str(launcher_path), run_name="__main__")

    assert exc_info.value.code == 0
    assert calls == [None]


def test_build_release_script_uses_gui_launcher():
    script = (REPO_ROOT / "scripts" / "build_release.ps1").read_text(
        encoding="utf-8"
    )

    assert "gui_main.py" in script
    assert "src\\md_to_doc\\gui\\app.py" not in script
