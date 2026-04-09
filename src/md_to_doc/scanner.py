from pathlib import Path

from .models import ConversionTask
from .paths import build_temp_dir


def scan_inputs(
    input_path: Path,
    recursive: bool,
    temp_root: Path | None = None,
) -> list[ConversionTask]:
    if input_path.is_file():
        candidates = [input_path]
    elif recursive:
        candidates = sorted(input_path.rglob("*.md"))
    else:
        candidates = sorted(input_path.glob("*.md"))

    return [
        ConversionTask(
            source_path=path,
            output_path=path.with_suffix(".docx"),
            temp_dir=build_temp_dir(
                source_path=path,
                input_root=input_path,
                temp_root=temp_root,
            ),
        )
        for path in candidates
    ]
