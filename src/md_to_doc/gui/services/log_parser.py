from src.md_to_doc.gui.models import LogEntry


def parse_log_line(line: str) -> LogEntry:
    lowered = line.lower()
    level = "info"
    segments = [segment.strip().lower() for segment in line.split("|")]
    if len(segments) >= 4:
        status = segments[2]
        if status == "fail":
            level = "error"
        elif status == "ok":
            level = "success"
    elif len(segments) == 3:
        status = segments[2]
        if status == "fail":
            level = "error"
        elif status == "ok":
            level = "success"
    elif "| fail |" in lowered or lowered.startswith("error"):
        level = "error"
    elif "| ok |" in lowered or lowered.startswith("success"):
        level = "success"
    return LogEntry(level=level, message=line.strip(), raw_line=line)
