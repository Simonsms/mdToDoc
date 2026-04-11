from dataclasses import dataclass, field

from src.md_to_doc.gui.models import (
    ConversionRequest,
    GuiSettings,
    HistoryRecord,
    LogEntry,
)


@dataclass(slots=True)
class AppState:
    current_request: ConversionRequest | None = None
    logs: list[LogEntry] = field(default_factory=list)
    settings: GuiSettings = field(default_factory=GuiSettings)
    history_records: list[HistoryRecord] = field(default_factory=list)
