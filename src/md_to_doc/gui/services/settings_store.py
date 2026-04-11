import json
from dataclasses import asdict
from pathlib import Path

from src.md_to_doc.environment import project_root
from src.md_to_doc.gui.models import GuiSettings
from src.md_to_doc.paths import build_default_config_path


class SettingsStore:
    def __init__(self, file_path: Path | None = None) -> None:
        self._file_path = file_path or (project_root() / ".gui-settings.json")

    def load(self) -> GuiSettings:
        defaults = self.default_settings()
        if not self._file_path.exists():
            return defaults

        try:
            data = json.loads(self._file_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return defaults

        return GuiSettings(
            template_path=str(data.get("template_path", defaults.template_path) or ""),
            output_path=str(data.get("output_path", defaults.output_path) or ""),
            config_path=str(data.get("config_path", defaults.config_path) or ""),
            recursive=bool(data.get("recursive", defaults.recursive)),
            keep_intermediate=bool(
                data.get("keep_intermediate", defaults.keep_intermediate)
            ),
            disable_word_postprocess=bool(
                data.get(
                    "disable_word_postprocess",
                    defaults.disable_word_postprocess,
                )
            ),
        )

    def save(self, settings: GuiSettings) -> GuiSettings:
        self._file_path.write_text(
            json.dumps(asdict(settings), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        return settings

    def default_settings(self) -> GuiSettings:
        root = project_root()
        template_path = root / "docTemplate" / "template.docx"
        config_path = build_default_config_path(root)
        output_path = root / "output"

        return GuiSettings(
            template_path=str(template_path) if template_path.exists() else "",
            output_path=str(output_path if output_path.exists() else root),
            config_path=str(config_path) if config_path.exists() else "",
            recursive=True,
            keep_intermediate=False,
            disable_word_postprocess=False,
        )
