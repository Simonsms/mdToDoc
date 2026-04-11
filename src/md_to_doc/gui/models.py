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


@dataclass(slots=True)
class GuiSettings:
    template_path: str = ""
    output_path: str = ""
    config_path: str = ""
    recursive: bool = False
    keep_intermediate: bool = False
    disable_word_postprocess: bool = False


@dataclass(slots=True)
class HistoryRecord:
    created_at: str
    status: str
    mode: str
    source_path: str
    template_path: str
    output_path: str
    config_path: str | None
    recursive: bool
    keep_intermediate: bool
    disable_word_postprocess: bool

    def to_request(self) -> ConversionRequest:
        return ConversionRequest(
            mode=self.mode,
            source_path=self.source_path,
            template_path=self.template_path,
            output_path=self.output_path,
            recursive=self.recursive,
            keep_intermediate=self.keep_intermediate,
            disable_word_postprocess=self.disable_word_postprocess,
            config_path=self.config_path,
        )
