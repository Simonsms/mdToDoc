import src.md_to_doc.gui.services.settings_store as settings_store_module
from src.md_to_doc.gui.models import GuiSettings
from src.md_to_doc.gui.services.settings_store import SettingsStore


def test_settings_store_uses_user_data_dir_by_default(tmp_path, monkeypatch):
    monkeypatch.setattr(settings_store_module, "user_data_dir", lambda: tmp_path)

    store = SettingsStore()
    store.save(
        GuiSettings(
            template_path="E:/tpl/template.docx",
            output_path="E:/out",
            config_path="E:/config/mapping.yaml",
            recursive=True,
            keep_intermediate=False,
            disable_word_postprocess=False,
        )
    )

    assert (tmp_path / ".gui-settings.json").exists()
