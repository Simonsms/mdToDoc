from dataclasses import dataclass
from pathlib import Path
from shutil import which
import subprocess


@dataclass(slots=True)
class CheckResult:
    name: str
    ok: bool
    required: bool
    detail: str


def check_pandoc() -> CheckResult:
    pandoc_path = which("pandoc")
    return CheckResult(
        name="pandoc",
        ok=pandoc_path is not None,
        required=True,
        detail=pandoc_path or "pandoc not found in PATH",
    )


def check_mermaid_cli() -> CheckResult:
    mermaid_path = which("mmdc")
    return CheckResult(
        name="mermaid-cli",
        ok=mermaid_path is not None,
        required=False,
        detail=mermaid_path or "mmdc not found in PATH",
    )


def check_template(template_path: Path | None) -> CheckResult:
    if template_path is None:
        return CheckResult(
            name="template",
            ok=True,
            required=False,
            detail="template path not provided",
        )
    return CheckResult(
        name="template",
        ok=template_path.exists(),
        required=True,
        detail=str(template_path) if template_path.exists() else f"template not found: {template_path}",
    )


def check_config(config_path: Path | None) -> CheckResult:
    if config_path is None:
        return CheckResult(
            name="config",
            ok=True,
            required=False,
            detail="config path not provided",
        )
    return CheckResult(
        name="config",
        ok=config_path.exists(),
        required=False,
        detail=str(config_path) if config_path.exists() else f"config not found: {config_path}",
    )


def check_word_com() -> CheckResult:
    command = (
        "$word = New-Object -ComObject Word.Application; "
        "$ver = $word.Version; "
        "$word.Quit(); "
        "Write-Output $ver"
    )
    try:
        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command", command],
            check=True,
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
    except subprocess.CalledProcessError as exc:
        detail = exc.stderr.strip() or exc.stdout.strip() or "Word COM check failed"
        return CheckResult(name="word-com", ok=False, required=True, detail=detail)

    return CheckResult(
        name="word-com",
        ok=True,
        required=True,
        detail=result.stdout.strip() or "Word COM available",
    )


def run_checks(
    template_path: Path | None = None,
    config_path: Path | None = None,
) -> list[CheckResult]:
    return [
        check_pandoc(),
        check_word_com(),
        check_mermaid_cli(),
        check_template(template_path),
        check_config(config_path),
    ]
