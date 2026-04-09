import locale
from pathlib import Path
import os
import subprocess
from typing import Any

import yaml


def get_subprocess_encoding() -> str:
    return locale.getpreferredencoding(False)


def load_mapping_config(config_path: Path) -> dict[str, Any]:
    with config_path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or {}
    return data


def build_pandoc_env(
    mapping_config: dict[str, Any],
    base_env: dict[str, str] | None = None,
) -> dict[str, str]:
    env = dict(base_env if base_env is not None else os.environ)

    heading_config = mapping_config.get("blocks", {}).get("heading", {})
    for level, style_config in heading_config.items():
        env[f"MD2DOC_HEADING_{level}_STYLE"] = str(style_config.get("style", ""))

    paragraph_config = mapping_config.get("blocks", {}).get("paragraph", {})
    env["MD2DOC_PARAGRAPH_FIRST_STYLE"] = str(
        paragraph_config.get("first_after_heading", {}).get("style", "")
    )
    env["MD2DOC_PARAGRAPH_NORMAL_STYLE"] = str(
        paragraph_config.get("normal", {}).get("style", "")
    )

    env["MD2DOC_CODE_BLOCK_STYLE"] = str(
        mapping_config.get("blocks", {}).get("code_block", {}).get("style", "")
    )
    env["MD2DOC_IMAGE_PARAGRAPH_STYLE"] = str(
        mapping_config.get("blocks", {}).get("image", {}).get("paragraph_style", "")
    )
    env["MD2DOC_IMAGE_CAPTION_STYLE"] = str(
        mapping_config.get("blocks", {}).get("image", {}).get("caption_style", "")
    )
    env["MD2DOC_TABLE_STYLE"] = str(
        mapping_config.get("blocks", {}).get("table", {}).get("style", "")
    )
    env["MD2DOC_TABLE_CAPTION_STYLE"] = str(
        mapping_config.get("blocks", {}).get("table", {}).get("caption_style", "")
    )
    env["MD2DOC_INLINE_CODE_STYLE"] = str(
        mapping_config.get("inline", {}).get("code", {}).get("style", "")
    )
    env["MD2DOC_USE_FIRST_H1_AS_TITLE"] = str(
        mapping_config.get("document", {}).get("use_first_h1_as_title", False)
    ).lower()
    return env


def build_pandoc_command(
    pandoc_path: Path,
    source_path: Path,
    output_path: Path,
    template_path: Path,
    filter_path: Path,
    document_options: dict[str, Any] | None = None,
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
