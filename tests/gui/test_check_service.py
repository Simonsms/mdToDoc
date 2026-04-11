from pathlib import Path

from src.md_to_doc.environment import CheckResult
from src.md_to_doc.gui.services import check_service as check_service_module
from src.md_to_doc.gui.services.check_service import CheckService


def test_check_service_initial_view_model_contains_five_pending_cards():
    view_model = CheckService().get_initial_view_model()
    assert len(view_model.items) == 5
    assert all(item.status == "pending" for item in view_model.items)
    assert all(item.title for item in view_model.items)


def test_check_service_run_check_returns_five_items_and_logs():
    result = CheckService().run_check()
    assert len(result.items) == 5
    assert len(result.logs) > 0


def test_check_service_run_check_uses_real_environment_results(monkeypatch, tmp_path: Path):
    template_dir = tmp_path / "docTemplate"
    config_dir = tmp_path / "config"
    template_dir.mkdir()
    config_dir.mkdir()
    template_path = template_dir / "template.docx"
    config_path = config_dir / "mapping.yaml"
    template_path.write_text("template", encoding="utf-8")
    config_path.write_text("mapping: {}", encoding="utf-8")

    seen: dict[str, Path | None] = {}

    def fake_run_checks(template_path=None, config_path=None):
        seen["template_path"] = template_path
        seen["config_path"] = config_path
        return [
            CheckResult(name="pandoc", ok=True, required=True, detail="E:\\tools\\pandoc.exe"),
            CheckResult(name="word-com", ok=True, required=True, detail="16.0"),
            CheckResult(name="mermaid-cli", ok=True, required=False, detail="E:\\md_doc\\node_modules\\.bin\\mmdc.cmd"),
            CheckResult(name="template", ok=True, required=True, detail=str(template_path)),
            CheckResult(name="config", ok=True, required=False, detail=str(config_path)),
        ]

    monkeypatch.setattr(check_service_module, "project_root", lambda: tmp_path, raising=False)
    monkeypatch.setattr(check_service_module, "run_checks", fake_run_checks, raising=False)

    result = CheckService().run_check()

    assert seen["template_path"] == template_path
    assert seen["config_path"] == config_path
    assert len(result.items) == 5
    assert any(item.key == "mermaid" and item.status == "success" for item in result.items)
    assert any("[CHECK] mermaid-cli:" in line for line in result.logs)
