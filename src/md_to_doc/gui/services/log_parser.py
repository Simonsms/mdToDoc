from src.md_to_doc.gui.models import LogEntry


def parse_log_line(line: str) -> LogEntry:
    lowered = line.lower()
    level = "info"
    if "| fail |" in lowered or "error" in lowered:
        level = "error"
    elif "| ok |" in lowered or "success" in lowered:
        level = "success"
    return LogEntry(level=level, message=line.strip(), raw_line=line)
