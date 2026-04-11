import sys
from dataclasses import dataclass
from pathlib import Path

from ..models import ConversionRequest, LogEntry
from ...runtime import bundled_cli_executable_path, is_frozen as is_frozen_runtime
from .log_parser import parse_log_line
from .process_runner import ProcessRunRequest, ProcessRunner


@dataclass(slots=True)
class FileStatusUpdate:
    file_name: str
    status: str
    message: str


@dataclass(slots=True)
class ConversionRunResult:
    exit_code: int
    updates: list[FileStatusUpdate]
    logs: list[LogEntry]
    raw_lines: list[str]


def parse_conversion_line(line: str) -> FileStatusUpdate:
    file_name, _stage, status, message = [
        part.strip() for part in line.split("|", maxsplit=3)
    ]
    status_map = {
        "ok": "success",
        "fail": "failed",
        "failed": "failed",
        "running": "running",
        "pending": "pending",
        "cancelled": "cancelled",
    }
    ui_status = status_map.get(status, "failed")
    return FileStatusUpdate(file_name=file_name, status=ui_status, message=message)


class ConversionService:
    def __init__(
        self,
        process_runner: ProcessRunner | None = None,
        python_executable: str | None = None,
        project_root: Path | None = None,
    ) -> None:
        self._process_runner = process_runner or ProcessRunner()
        self._python_executable = python_executable or sys.executable
        self._project_root = project_root or Path(__file__).resolve().parents[4]

    def run(self, request: ConversionRequest) -> ConversionRunResult:
        run_request = ProcessRunRequest(
            command=self._build_command(request),
            working_directory=str(self._project_root),
        )
        process_result = self._process_runner.run(run_request)
        raw_lines = process_result.stdout_lines + process_result.stderr_lines
        updates = [
            parse_conversion_line(line)
            for line in process_result.stdout_lines
            if self._is_conversion_status_line(line)
        ]
        logs = [parse_log_line(line) for line in raw_lines]
        return ConversionRunResult(
            exit_code=process_result.exit_code,
            updates=updates,
            logs=logs,
            raw_lines=raw_lines,
        )

    def cancel(self) -> bool:
        cancel = getattr(self._process_runner, "cancel", None)
        if cancel is None:
            return False
        return bool(cancel())

    def start(self, request, on_log, on_update, on_finished) -> None:
        raw_lines: list[str] = []
        logs: list[LogEntry] = []
        updates: list[FileStatusUpdate] = []

        def handle_stdout_line(line: str) -> None:
            raw_lines.append(line)
            logs.append(parse_log_line(line))
            on_log(line)
            if self._is_conversion_status_line(line):
                update = parse_conversion_line(line)
                updates.append(update)
                on_update(update)

        def handle_stderr_line(line: str) -> None:
            raw_lines.append(line)
            logs.append(parse_log_line(line))
            on_log(line)

        def handle_finished(exit_code: int) -> None:
            on_finished(
                ConversionRunResult(
                    exit_code=exit_code,
                    updates=list(updates),
                    logs=list(logs),
                    raw_lines=list(raw_lines),
                )
            )

        run_request = ProcessRunRequest(
            command=self._build_command(request),
            working_directory=str(self._project_root),
        )
        start = getattr(self._process_runner, "start", None)
        if start is None:
            result = self.run(request)
            for line in result.raw_lines:
                on_log(line)
            for update in result.updates:
                on_update(update)
            on_finished(result)
            return

        start(
            run_request,
            on_stdout_line=handle_stdout_line,
            on_stderr_line=handle_stderr_line,
            on_finished=handle_finished,
        )

    def _build_command(self, request: ConversionRequest) -> list[str]:
        if is_frozen_runtime():
            command = [
                str(bundled_cli_executable_path(self._project_root)),
                "convert",
                "--input",
                request.source_path,
                "--template",
                request.template_path,
                "--output",
                request.output_path,
            ]
        else:
            command = [
                self._python_executable,
                "-u",
                str(self._project_root / "main.py"),
                "convert",
                "--input",
                request.source_path,
                "--template",
                request.template_path,
                "--output",
                request.output_path,
            ]
        if request.config_path:
            command.extend(["--config", request.config_path])
        if request.recursive:
            command.append("--recursive")
        if request.keep_intermediate:
            command.append("--keep-intermediate")
        if request.disable_word_postprocess:
            command.append("--disable-word-postprocess")
        return command

    @staticmethod
    def _is_conversion_status_line(line: str) -> bool:
        return line.count("|") >= 3
