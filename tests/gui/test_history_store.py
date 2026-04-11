import json

import src.md_to_doc.gui.services.history_store as history_store_module
from src.md_to_doc.gui.services.history_store import HistoryStore


def test_history_store_skips_pytest_temp_records(tmp_path, monkeypatch):
    history_file = tmp_path / ".gui-history.json"
    history_file.write_text(
        json.dumps(
            [
                {
                    "created_at": "2026-04-11 00:05:00",
                    "status": "成功",
                    "mode": "single_file",
                    "source_path": "C:\\Users\\赵祥\\AppData\\Local\\Temp\\pytest-of-赵祥\\pytest-220\\case\\demo.md",
                    "template_path": "C:\\Users\\赵祥\\AppData\\Local\\Temp\\pytest-of-赵祥\\pytest-220\\case\\template.docx",
                    "output_path": "C:\\Users\\赵祥\\AppData\\Local\\Temp\\pytest-of-赵祥\\pytest-220\\case\\out",
                    "config_path": "E:\\md_doc\\config\\mapping.yaml",
                    "recursive": False,
                    "keep_intermediate": False,
                    "disable_word_postprocess": False,
                }
            ],
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    monkeypatch.setattr(history_store_module, "project_root", lambda: tmp_path)
    store = HistoryStore()

    assert store.load() == []
