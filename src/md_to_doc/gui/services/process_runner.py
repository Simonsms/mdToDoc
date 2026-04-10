from dataclasses import dataclass, field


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


class ProcessRunner:
    """Task 4 最小骨架，后续任务再接入真实子进程执行。"""

    def run(self, request: ProcessRunRequest) -> ProcessRunResult:
        _ = request
        return ProcessRunResult(exit_code=0, stdout_lines=[], stderr_lines=[])
