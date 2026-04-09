from pathlib import Path
import re


MERMAID_BLOCK = re.compile(r"```mermaid\r?\n(.*?)\r?\n```", re.DOTALL)
DECORATIVE_SYMBOLS = ["🔴", "✅", "⭐"]


def replace_mermaid_blocks(markdown_text: str, asset_dir: Path) -> str:
    asset_dir.mkdir(parents=True, exist_ok=True)

    def repl(match: re.Match[str]) -> str:
        image_name = f"mermaid-{abs(hash(match.group(1)))}.png"
        image_path = asset_dir / image_name
        image_path.touch()
        return f"![mermaid-diagram]({image_path.as_posix()})"

    return MERMAID_BLOCK.sub(repl, markdown_text)


def strip_generated_symbols(text: str) -> str:
    for symbol in DECORATIVE_SYMBOLS:
        text = text.replace(symbol, "")
    return text.strip()
