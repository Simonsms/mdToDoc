from pathlib import Path


def build_relative_source_path(
    source_path: Path,
    input_root: Path | None = None,
) -> Path:
    base_path = input_root.parent if input_root and input_root.is_file() else input_root
    if base_path is None:
        return Path(source_path.name)

    try:
        return source_path.relative_to(base_path)
    except ValueError:
        return Path(source_path.name)


def build_temp_dir(
    source_path: Path,
    input_root: Path | None = None,
    temp_root: Path | None = None,
) -> Path:
    if temp_root is None:
        return source_path.parent / ".tmp"

    relative_source = build_relative_source_path(source_path, input_root)
    return temp_root / relative_source.with_suffix("")


def build_filter_path(project_root: Path) -> Path:
    return project_root / "filters" / "md_to_docx.lua"


def build_default_config_path(project_root: Path) -> Path:
    return project_root / "config" / "mapping.yaml"


def build_cli_temp_root(temp_dir: str | None) -> Path | None:
    if temp_dir is None:
        return None
    return Path(temp_dir)


def build_cli_config_path(config: str | None, project_root: Path) -> Path:
    if config is None:
        return build_default_config_path(project_root)
    return Path(config)


def build_cli_filter_path(project_root: Path) -> Path:
    return build_filter_path(project_root)
