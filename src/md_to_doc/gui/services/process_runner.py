import os
import subprocess
from dataclasses import dataclass, field

from PySide6.QtCore import QObject, QProcess, QProcessEnvironment


@dataclass(slots=True)
class ProcessRunRequest:
    command: list[str]
    working_directory: str | None = None
    environment: dict[str, str] = field(default_factory=dict)


@dataclass(slots=True)
class ProcessRunResult:
    exit_code: int
    stdout_lines: list[str]
    stderr_lines: list[str]


class ProcessRunner(QObject):
    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._process = None
        self._stdout_buffer = ""
        self._stderr_buffer = ""
        self._on_stdout_line = None
        self._on_stderr_line = None
        self._on_finished = None

    def run(self, request: ProcessRunRequest) -> ProcessRunResult:
        environment = self._build_environment(request.environment)
        completed = subprocess.run(
            request.command,
            cwd=request.working_directory,
            env=environment,
            text=True,
            capture_output=True,
            check=False,
            encoding="utf-8",
            errors="replace",
        )
        return ProcessRunResult(
            exit_code=completed.returncode,
            stdout_lines=_split_lines(completed.stdout),
            stderr_lines=_split_lines(completed.stderr),
        )

    def start(self, request, on_stdout_line, on_stderr_line, on_finished) -> None:
        if self._process is not None and self._process.state() != QProcess.NotRunning:
            raise RuntimeError("Process is already running")

        process = QProcess(self)
        if request.working_directory:
            process.setWorkingDirectory(request.working_directory)

        environment = QProcessEnvironment.systemEnvironment()
        for key, value in self._build_environment(request.environment).items():
            environment.insert(key, value)
        process.setProcessEnvironment(environment)

        self._process = process
        self._stdout_buffer = ""
        self._stderr_buffer = ""
        self._on_stdout_line = on_stdout_line
        self._on_stderr_line = on_stderr_line
        self._on_finished = on_finished

        process.readyReadStandardOutput.connect(self._drain_stdout)
        process.readyReadStandardError.connect(self._drain_stderr)
        process.finished.connect(self._handle_finished)
        process.start(request.command[0], request.command[1:])

    def cancel(self) -> bool:
        if self._process is None or self._process.state() == QProcess.NotRunning:
            return False
        self._process.kill()
        self._process.waitForFinished(3000)
        return True

    def _drain_stdout(self) -> None:
        if self._process is None:
            return
        chunk = bytes(self._process.readAllStandardOutput().data()).decode(
            "utf-8", errors="replace"
        )
        self._stdout_buffer = _emit_lines(
            self._stdout_buffer + chunk,
            self._on_stdout_line,
        )

    def _drain_stderr(self) -> None:
        if self._process is None:
            return
        chunk = bytes(self._process.readAllStandardError().data()).decode(
            "utf-8", errors="replace"
        )
        self._stderr_buffer = _emit_lines(
            self._stderr_buffer + chunk,
            self._on_stderr_line,
        )

    def _handle_finished(self, exit_code: int, _exit_status: int) -> None:
        self._drain_stdout()
        self._drain_stderr()
        if self._stdout_buffer and self._on_stdout_line is not None:
            self._on_stdout_line(self._stdout_buffer)
        if self._stderr_buffer and self._on_stderr_line is not None:
            self._on_stderr_line(self._stderr_buffer)
        self._stdout_buffer = ""
        self._stderr_buffer = ""

        callback = self._on_finished
        self._process = None
        self._on_stdout_line = None
        self._on_stderr_line = None
        self._on_finished = None

        if callback is not None:
            callback(exit_code)

    @staticmethod
    def _build_environment(overrides: dict[str, str]) -> dict[str, str]:
        environment = os.environ.copy()
        environment["PYTHONIOENCODING"] = "utf-8"
        environment["PYTHONUTF8"] = "1"
        environment.update(overrides)
        return environment


def _split_lines(text: str) -> list[str]:
    return [line for line in text.splitlines() if line]


def _emit_lines(buffer: str, callback) -> str:
    lines = buffer.splitlines(keepends=True)
    remainder = ""
    for line in lines:
        if line.endswith("\n") or line.endswith("\r"):
            if callback is not None:
                callback(line.rstrip("\r\n"))
            continue
        remainder += line
    return remainder
