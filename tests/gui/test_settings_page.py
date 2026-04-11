from PySide6.QtCore import Qt
from PySide6.QtWidgets import QLabel

from src.md_to_doc.gui.models import GuiSettings
from src.md_to_doc.gui.pages.settings_page import SettingsPage


def test_settings_page_renders_and_emits_saved_settings(qtbot, tmp_path):
    template_file = tmp_path / "template.docx"
    output_dir = tmp_path / "output"
    config_file = tmp_path / "mapping.yaml"
    template_file.write_text("template", encoding="utf-8")
    output_dir.mkdir()
    config_file.write_text("name: demo", encoding="utf-8")

    page = SettingsPage()
    qtbot.addWidget(page)
    page.set_settings(
        GuiSettings(
            template_path=str(template_file),
            output_path=str(output_dir),
            config_path=str(config_file),
            recursive=True,
            keep_intermediate=True,
            disable_word_postprocess=False,
        )
    )

    captured = []
    page.settings_saved.connect(captured.append)

    qtbot.mouseClick(page.save_button(), Qt.MouseButton.LeftButton)

    assert len(captured) == 1
    assert captured[0] == GuiSettings(
        template_path=str(template_file),
        output_path=str(output_dir),
        config_path=str(config_file),
        recursive=True,
        keep_intermediate=True,
        disable_word_postprocess=False,
    )


def test_settings_page_uses_desktop_copy(qtbot):
    page = SettingsPage()
    qtbot.addWidget(page)

    labels = {label.text() for label in page.findChildren(QLabel)}

    assert "默认设置" in labels
    assert "保存后会自动回填到工作台，减少重复选择路径。" in labels
    assert "保存默认设置" in {button.text() for button in page.findChildren(type(page.save_button()))}
