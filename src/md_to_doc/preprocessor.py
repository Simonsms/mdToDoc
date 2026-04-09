from pathlib import Path
import re
import subprocess

from .environment import local_mermaid_candidates, resolve_tool_path


MERMAID_BLOCK = re.compile(r"```mermaid\r?\n(.*?)\r?\n```", re.DOTALL)
DECORATIVE_SYMBOLS = ["🔴", "✅", "⭐"]


def strip_manual_toc(markdown_text: str) -> str:
    lines = markdown_text.splitlines()
    result: list[str] = []
    i = 0

    while i < len(lines):
        line = lines[i]
        if line.strip().startswith("#"):
            heading_text = line.lstrip("#").strip()
            if heading_text == "目录":
                i += 1
                while i < len(lines):
                    current = lines[i]
                    stripped = current.strip()
                    if stripped.startswith("#"):
                        break
                    if stripped == "" or stripped.startswith("- ") or stripped.startswith("* ") or stripped.startswith("["):
                        i += 1
                        continue
                    break
                continue

        result.append(line)
        i += 1

    cleaned = "\n".join(result).strip()
    return cleaned + "\n"


def build_mermaid_command(
    mmdc_path: Path,
    input_path: Path,
    output_path: Path,
) -> list[str]:
    return [
        str(mmdc_path),
        "-i",
        str(input_path),
        "-o",
        str(output_path),
        "-b",
        "transparent",
    ]


def render_mermaid_diagram(diagram_text: str, asset_dir: Path) -> Path:
    mmdc_path = resolve_tool_path("mmdc", local_mermaid_candidates())
    if mmdc_path is None:
        raise FileNotFoundError("mmdc not found in PATH or node_modules/.bin")

    asset_dir.mkdir(parents=True, exist_ok=True)
    stable_name = f"mermaid-{abs(hash(diagram_text))}"
    source_path = asset_dir / f"{stable_name}.mmd"
    output_path = asset_dir / f"{stable_name}.png"
    source_path.write_text(diagram_text, encoding="utf-8")

    command = build_mermaid_command(
        mmdc_path=mmdc_path,
        input_path=source_path,
        output_path=output_path,
    )
    subprocess.run(
        command,
        check=True,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return output_path


def replace_mermaid_blocks(markdown_text: str, asset_dir: Path) -> str:
    asset_dir.mkdir(parents=True, exist_ok=True)

    def repl(match: re.Match[str]) -> str:
        image_path = render_mermaid_diagram(match.group(1), asset_dir)
        return f"![mermaid-diagram]({image_path.as_posix()})"

    return MERMAID_BLOCK.sub(repl, markdown_text)


def strip_generated_symbols(text: str) -> str:
    for symbol in DECORATIVE_SYMBOLS:
        text = text.replace(symbol, "")
    return text.strip()
