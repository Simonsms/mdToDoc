from pathlib import Path
import subprocess


def build_pandoc_command(
    pandoc_path: Path,
    source_path: Path,
    output_path: Path,
    template_path: Path,
    filter_path: Path,
) -> list[str]:
    return [
        str(pandoc_path),
        str(source_path),
        "-o",
        str(output_path),
        "--reference-doc",
        str(template_path),
        "--lua-filter",
        str(filter_path),
    ]


def run_pandoc(command: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        command,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
