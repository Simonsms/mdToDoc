from dataclasses import dataclass


@dataclass(slots=True)
class ConversionRequest:
    mode: str
    source_path: str
    template_path: str
    output_path: str
    recursive: bool
    keep_intermediate: bool
    disable_word_postprocess: bool
    config_path: str | None = None


@dataclass(slots=True)
class LogEntry:
    level: str
    message: str
    raw_line: str
