import locale
from pathlib import Path
import os
import subprocess
from typing import Any

import yaml


def get_subprocess_encoding() -> str:
    return locale.getpreferredencoding(False)


def _deep_merge(base: dict[str, Any], overlay: dict[str, Any]) -> dict[str, Any]:
    merged = dict(base)
    for key, value in overlay.items():
        if isinstance(value, dict) and isinstance(merged.get(key), dict):
            merged[key] = _deep_merge(merged[key], value)
            continue
        merged[key] = value
    return merged


def _load_yaml_file(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle) or {}


STYLE_ENV_MAPPINGS: tuple[tuple[str, tuple[str, ...], str], ...] = (
    ("MD2DOC_PARAGRAPH_FIRST_STYLE", ("blocks", "paragraph", "first_after_heading", "style"), ""),
    ("MD2DOC_PARAGRAPH_NORMAL_STYLE", ("blocks", "paragraph", "normal", "style"), ""),
    ("MD2DOC_CODE_BLOCK_STYLE", ("blocks", "code_block", "style"), ""),
    ("MD2DOC_IMAGE_PARAGRAPH_STYLE", ("blocks", "image", "paragraph_style"), ""),
    ("MD2DOC_IMAGE_CAPTION_STYLE", ("blocks", "image", "caption_style"), ""),
    ("MD2DOC_TABLE_STYLE", ("blocks", "table", "style"), ""),
    ("MD2DOC_TABLE_CAPTION_STYLE", ("blocks", "table", "caption_style"), ""),
    ("MD2DOC_INLINE_CODE_STYLE", ("inline", "code", "style"), ""),
)


def _get_nested_value(
    data: dict[str, Any],
    path: tuple[str, ...],
    default: Any = "",
) -> Any:
    current: Any = data
    for key in path:
        if not isinstance(current, dict):
            return default
        current = current.get(key)
        if current is None:
            return default
    return current


def load_mapping_config(config_path: Path) -> dict[str, Any]:
    config_dir = config_path.parent
    merged: dict[str, Any] = {}

    for sidecar_name, target_key in (
        ("document.yaml", "document"),
        ("content_rules.yaml", "content_rules"),
    ):
        sidecar_path = config_dir / sidecar_name
        if not sidecar_path.exists():
            continue

        sidecar_data = _load_yaml_file(sidecar_path)
        if target_key == "content_rules":
            sidecar_data = {target_key: sidecar_data}

        merged = _deep_merge(merged, sidecar_data)

    mapping_data = _load_yaml_file(config_path)
    return _deep_merge(merged, mapping_data)


def build_pandoc_env(
    mapping_config: dict[str, Any],
    base_env: dict[str, str] | None = None,
) -> dict[str, str]:
    env = dict(base_env if base_env is not None else os.environ)

    heading_config = _get_nested_value(mapping_config, ("blocks", "heading"), {})
    for level, style_config in heading_config.items():
        env[f"MD2DOC_HEADING_{level}_STYLE"] = str(style_config.get("style", ""))

    for env_name, path, default in STYLE_ENV_MAPPINGS:
        env[env_name] = str(_get_nested_value(mapping_config, path, default))

    env["MD2DOC_USE_FIRST_H1_AS_TITLE"] = str(
        _get_nested_value(mapping_config, ("document", "use_first_h1_as_title"), False)
    ).lower()
    return env


def build_pandoc_command(
    pandoc_path: Path,
    source_path: Path,
    output_path: Path,
    template_path: Path,
    filter_path: Path,
    document_options: dict[str, Any] | None = None,
    toc_title: str | None = None,
) -> list[str]:
    command = [
        str(pandoc_path),
        str(source_path),
        "-o",
        str(output_path),
        "--reference-doc",
        str(template_path),
        "--lua-filter",
        str(filter_path),
    ]
    if document_options and document_options.get("generate_toc"):
        command.append("--toc")
        resolved_toc_title = toc_title
        if resolved_toc_title is None:
            resolved_toc_title = str(document_options.get("toc_title", "目录"))
        if resolved_toc_title:
            command.extend(["-M", f"toc-title={resolved_toc_title}"])
    return command


def run_pandoc(
    command: list[str],
    extra_env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess[str]:
    encoding = get_subprocess_encoding()
    return subprocess.run(
        command,
        check=True,
        capture_output=True,
        text=True,
        encoding=encoding,
        errors="replace",
        env=extra_env,
    )
