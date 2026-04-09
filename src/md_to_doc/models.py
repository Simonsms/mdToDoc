from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class ConversionTask:
    source_path: Path
    output_path: Path
    temp_dir: Path
