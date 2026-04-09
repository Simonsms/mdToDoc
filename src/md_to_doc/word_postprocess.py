from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class PostProcessOptions:
    update_fields: bool = True
    update_toc: bool = True
    center_images: bool = True
    fit_wide_tables: bool = True


def post_process_docx(docx_path: Path, options: PostProcessOptions) -> None:
    if not docx_path.exists():
        raise FileNotFoundError(docx_path)
