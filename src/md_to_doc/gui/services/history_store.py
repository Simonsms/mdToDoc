import json
from dataclasses import asdict
from pathlib import Path

from src.md_to_doc.gui.models import HistoryRecord
from src.md_to_doc.runtime import application_root, user_data_dir


class HistoryStore:
    def __init__(self, file_path: Path | None = None, limit: int = 50) -> None:
        default_path = user_data_dir() / ".gui-history.json"
        self._file_path = file_path or default_path
        self._limit = limit
        self._filter_test_artifacts = self._file_path == default_path or (
            self._file_path == application_root() / ".gui-history.json"
        )

    def load(self) -> list[HistoryRecord]:
        if not self._file_path.exists():
            return []

        try:
            data = json.loads(self._file_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return []

        if not isinstance(data, list):
            return []

        records: list[HistoryRecord] = []
        for item in data:
            if not isinstance(item, dict):
                continue
            record = HistoryRecord(
                created_at=str(item.get("created_at", "")),
                status=str(item.get("status", "失败")),
                mode=str(item.get("mode", "single_file")),
                source_path=str(item.get("source_path", "")),
                template_path=str(item.get("template_path", "")),
                output_path=str(item.get("output_path", "")),
                config_path=item.get("config_path"),
                recursive=bool(item.get("recursive", False)),
                keep_intermediate=bool(item.get("keep_intermediate", False)),
                disable_word_postprocess=bool(
                    item.get("disable_word_postprocess", False)
                ),
            )
            if self._filter_test_artifacts and self._is_test_artifact(record):
                continue
            records.append(record)
        return records

    def append(self, record: HistoryRecord) -> list[HistoryRecord]:
        records = [record, *self.load()]
        self.save(records[: self._limit])
        return records[: self._limit]

    def save(self, records: list[HistoryRecord]) -> None:
        self._file_path.parent.mkdir(parents=True, exist_ok=True)
        self._file_path.write_text(
            json.dumps(
                [asdict(record) for record in records[: self._limit]],
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )

    def _is_test_artifact(self, record: HistoryRecord) -> bool:
        values = (
            record.source_path,
            record.template_path,
            record.output_path,
            record.config_path or "",
        )
        return any("pytest-of-" in value for value in values)
