from pathlib import Path

from .models import ConversionTask
from .paths import build_relative_source_path, build_temp_dir


def _is_intermediate_markdown(path: Path) -> bool:
    return ".tmp" in path.parts


def scan_inputs(
    input_path: Path,
    recursive: bool,
    temp_root: Path | None = None,
) -> list[ConversionTask]:
    if input_path.is_file():
        candidates = [input_path]
    elif recursive:
        candidates = sorted(
            path for path in input_path.rglob("*.md") if not _is_intermediate_markdown(path)
        )
    else:
        candidates = sorted(input_path.glob("*.md"))

    return [
        ConversionTask(
            source_path=path,
            temp_dir=build_temp_dir(
                source_path=path,
                input_root=input_path,
                temp_root=temp_root,
            ),
            relative_path=build_relative_source_path(
                source_path=path,
                input_root=input_path,
            ),
        )
        for path in candidates
    ]
