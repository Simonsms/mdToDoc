from dataclasses import dataclass
from pathlib import Path
from shutil import which
import subprocess

from src.md_to_doc.runtime import resource_root


WORD_COM_CHECK_TIMEOUT_SECONDS = 15


@dataclass(slots=True)
class CheckResult:
    name: str
    ok: bool
    required: bool
    detail: str


def project_root() -> Path:
    return resource_root()


def resolve_tool_path(tool_name: str, local_candidates: list[Path]) -> Path | None:
    for candidate in local_candidates:
        if candidate.exists():
            return candidate

    system_path = which(tool_name)
    if system_path:
        return Path(system_path)
    return None


def local_pandoc_candidates() -> list[Path]:
    root = project_root()
    direct = [
        root / "tools" / "pandoc" / "pandoc.exe",
        root / "tools" / "pandoc" / "pandoc",
    ]
    versioned = sorted((root / "tools" / "pandoc").glob("pandoc-*/pandoc.exe"))
    return direct + versioned


def local_mermaid_candidates() -> list[Path]:
    root = project_root()
    return [
        root / "tools" / "mermaid-cli" / "node_modules" / ".bin" / "mmdc.cmd",
        root / "tools" / "mermaid-cli" / "node_modules" / ".bin" / "mmdc",
        root / "node_modules" / ".bin" / "mmdc.cmd",
        root / "node_modules" / ".bin" / "mmdc",
    ]


def check_pandoc() -> CheckResult:
    pandoc_path = resolve_tool_path("pandoc", local_pandoc_candidates())
    return CheckResult(
        name="pandoc",
        ok=pandoc_path is not None,
        required=True,
        detail=str(pandoc_path) if pandoc_path else "pandoc not found in PATH or tools/pandoc",
    )


def check_mermaid_cli() -> CheckResult:
    mermaid_path = resolve_tool_path("mmdc", local_mermaid_candidates())
    return CheckResult(
        name="mermaid-cli",
        ok=mermaid_path is not None,
        required=False,
        detail=str(mermaid_path) if mermaid_path else "mmdc not found in PATH or node_modules/.bin",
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
            timeout=WORD_COM_CHECK_TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired:
        return CheckResult(
            name="word-com",
            ok=False,
            required=True,
            detail=(
                "Word COM check timed out after "
                f"{WORD_COM_CHECK_TIMEOUT_SECONDS} seconds"
            ),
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
