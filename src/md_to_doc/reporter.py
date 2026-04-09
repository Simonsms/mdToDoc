from dataclasses import dataclass
import subprocess


@dataclass(slots=True)
class ReportItem:
    file_name: str
    stage: str
    status: str
    message: str


def format_report_item(item: ReportItem) -> str:
    return f"{item.file_name} | {item.stage} | {item.status} | {item.message}"


def format_exception_message(error: Exception) -> str:
    if isinstance(error, subprocess.CalledProcessError):
        stderr = (error.stderr or "").strip()
        stdout = (error.stdout or "").strip()
        if stderr:
            return stderr
        if stdout:
            return stdout
    return str(error)
