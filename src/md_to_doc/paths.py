from pathlib import Path


def build_temp_dir(source_path: Path) -> Path:
    return source_path.parent / ".tmp"
