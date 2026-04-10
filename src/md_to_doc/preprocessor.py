import hashlib
from pathlib import Path
import re
import subprocess

from .environment import local_mermaid_candidates, resolve_tool_path


MERMAID_BLOCK = re.compile(r"```mermaid\r?\n(.*?)\r?\n```", re.DOTALL)
DECORATIVE_SYMBOLS = ["🔴", "✅", "⭐", "✓", "✔"]
CHINESE_DIGITS = {
    "零": 0,
    "一": 1,
    "二": 2,
    "三": 3,
    "四": 4,
    "五": 5,
    "六": 6,
    "七": 7,
    "八": 8,
    "九": 9,
    "两": 2,
}
CHINESE_UNITS = {"十": 10, "百": 100, "千": 1000}


def strip_horizontal_rules(markdown_text: str) -> str:
    lines = markdown_text.splitlines()
    kept: list[str] = []
    in_fence = False
    front_matter_end = -1

    if lines and lines[0].strip() == "---":
        for index in range(1, len(lines)):
            if lines[index].strip() in {"---", "..."}:
                metadata_lines = [line for line in lines[1:index] if line.strip()]
                if metadata_lines and any(":" in line for line in metadata_lines):
                    front_matter_end = index
                break

    for index, line in enumerate(lines):
        stripped = line.strip()
        if index <= front_matter_end:
            kept.append(line)
            continue

        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            kept.append(line)
            continue

        if in_fence:
            kept.append(line)
            continue

        if stripped in {"---", "***", "___"}:
            continue
        kept.append(line)

    cleaned = "\n".join(kept).strip()
    return cleaned + "\n"


def clean_special_symbols(
    markdown_text: str,
    allow_special_symbols: bool,
    configured_symbols: list[str] | None = None,
) -> str:
    if allow_special_symbols:
        return markdown_text

    symbols = list(dict.fromkeys(DECORATIVE_SYMBOLS + list(configured_symbols or [])))
    lines = markdown_text.splitlines()
    cleaned_lines: list[str] = []
    in_fence = False

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            cleaned_lines.append(line)
            continue

        if in_fence:
            cleaned_lines.append(line)
            continue

        cleaned_line = line
        for symbol in symbols:
            cleaned_line = cleaned_line.replace(symbol, "")
        cleaned_lines.append(cleaned_line)

    return "\n".join(cleaned_lines).strip() + "\n"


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


def _extract_heading_text(line: str) -> tuple[int, str] | None:
    match = re.match(r"^(#{2,6})\s+(.*)$", line)
    if not match:
        return None
    return len(match.group(1)), match.group(2).strip()


def _has_numeric_prefix(text: str) -> bool:
    return re.match(r"^\d+(\.\d+)*[\s、.]", text) is not None


def _parse_chinese_numeral(token: str) -> int | None:
    if not token:
        return None

    total = 0
    current = 0

    for char in token:
        if char in CHINESE_DIGITS:
            current = CHINESE_DIGITS[char]
            continue
        if char in CHINESE_UNITS:
            if current == 0:
                current = 1
            total += current * CHINESE_UNITS[char]
            current = 0
            continue
        return None

    return total + current


def _extract_outline_numbers(text: str) -> tuple[int, ...] | None:
    match = re.match(r"^(\d+(?:\.\d+){0,4})[\s、.]", text)
    if match is None:
        return None
    return tuple(int(part) for part in match.group(1).split("."))


def _extract_level_2_sequence(text: str) -> int | None:
    numeric_match = re.match(r"^(\d+)[\s、.]", text)
    if numeric_match is not None:
        return int(numeric_match.group(1))

    chinese_match = re.match(r"^([零一二三四五六七八九十百千两]+)[、.．]", text)
    if chinese_match is None:
        return None

    return _parse_chinese_numeral(chinese_match.group(1))


def apply_heading_numbering(markdown_text: str, mode: str) -> str:
    if mode != "fill_missing":
        return markdown_text

    lines = markdown_text.splitlines()
    counters = {2: 0, 3: 0, 4: 0}
    numbered_lines: list[str] = []

    for line in lines:
        parsed = _extract_heading_text(line)
        if parsed is None:
            numbered_lines.append(line)
            continue

        level, text = parsed
        if level == 2:
            explicit_level_2 = _extract_level_2_sequence(text)
            if explicit_level_2 is not None:
                counters[2] = explicit_level_2
            else:
                counters[2] += 1
            counters[3] = 0
            counters[4] = 0
            numbered_lines.append(line)
            continue

        if level == 3:
            explicit_numbers = _extract_outline_numbers(text)
            if explicit_numbers is not None and len(explicit_numbers) >= 2:
                counters[2] = explicit_numbers[0]
                counters[3] = explicit_numbers[1]
                counters[4] = 0
                numbered_lines.append(line)
                continue

            counters[3] += 1
            counters[4] = 0
            if not _has_numeric_prefix(text) and counters[2] > 0:
                text = f"{counters[2]}.{counters[3]} {text}"
            numbered_lines.append(f"{'#' * level} {text}")
            continue

        if level == 4:
            explicit_numbers = _extract_outline_numbers(text)
            if explicit_numbers is not None and len(explicit_numbers) >= 3:
                counters[2] = explicit_numbers[0]
                counters[3] = explicit_numbers[1]
                counters[4] = explicit_numbers[2]
                numbered_lines.append(line)
                continue

            counters[4] += 1
            if not _has_numeric_prefix(text) and counters[2] > 0 and counters[3] > 0:
                text = f"{counters[2]}.{counters[3]}.{counters[4]} {text}"
            numbered_lines.append(f"{'#' * level} {text}")
            continue

        numbered_lines.append(line)

    return "\n".join(numbered_lines).strip() + "\n"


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


def render_mermaid_diagram(diagram_text: str, asset_dir: Path) -> tuple[Path, list[Path]]:
    mmdc_path = resolve_tool_path("mmdc", local_mermaid_candidates())
    if mmdc_path is None:
        raise FileNotFoundError("mmdc not found in PATH or node_modules/.bin")

    asset_dir.mkdir(parents=True, exist_ok=True)
    diagram_hash = hashlib.md5(diagram_text.encode("utf-8")).hexdigest()[:12]
    stable_name = f"mermaid-{diagram_hash}"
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
    return output_path, [source_path, output_path]


def replace_mermaid_blocks(markdown_text: str, asset_dir: Path) -> str:
    rendered, _assets = replace_mermaid_blocks_with_assets(markdown_text, asset_dir)
    return rendered


def replace_mermaid_blocks_with_assets(
    markdown_text: str,
    asset_dir: Path,
) -> tuple[str, list[Path]]:
    asset_dir.mkdir(parents=True, exist_ok=True)
    generated_assets: list[Path] = []

    def repl(match: re.Match[str]) -> str:
        image_path, assets = render_mermaid_diagram(match.group(1), asset_dir)
        generated_assets.extend(assets)
        return f"![mermaid-diagram]({image_path.as_posix()})"

    return MERMAID_BLOCK.sub(repl, markdown_text), generated_assets


def strip_generated_symbols(text: str) -> str:
    for symbol in DECORATIVE_SYMBOLS:
        text = text.replace(symbol, "")
    return text.strip()


def extract_document_topic(markdown_text: str, fallback_name: str) -> str:
    for line in markdown_text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        match = re.match(r"^#\s+(.*)$", stripped)
        if match is not None:
            topic = match.group(1).strip()
            if topic:
                return topic
    return fallback_name.strip()
