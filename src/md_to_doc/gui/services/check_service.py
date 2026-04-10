from dataclasses import dataclass


CHECK_LABELS: dict[str, str] = {
    "pandoc": "Pandoc",
    "python": "Python 运行时",
    "word": "Microsoft Word",
    "vsto": "VSTO 组件",
    "template": "模板目录",
}

STATIC_CHECK_LINES: tuple[str, ...] = (
    "pandoc: OK - 路径 E:\\tools\\pandoc.exe | 版本 3.1.8",
    "python: OK - 路径 E:\\md_doc\\.venv\\Scripts\\python.exe | 版本 3.13.1",
    "word: OK - 路径 C:\\Program Files\\Microsoft Office\\root\\Office16\\WINWORD.EXE | 版本 16.0",
    "vsto: FAILED - 未检测到 VSTO 运行时",
    "template: OK - 路径 E:\\md_doc\\templates | 版本 2026.04",
)


@dataclass(slots=True)
class CheckItemViewModel:
    key: str
    status: str
    detail: str


@dataclass(slots=True)
class CheckResultViewModel:
    items: list[CheckItemViewModel]
    diagnostics: str
    logs: list[str]


def parse_check_line(line: str) -> CheckItemViewModel:
    key, rest = line.split(":", maxsplit=1)
    status = "success" if "OK -" in rest else "failed"
    return CheckItemViewModel(key=key.strip(), status=status, detail=rest.strip())


class CheckService:
    def get_initial_items(self) -> list[CheckItemViewModel]:
        return [
            CheckItemViewModel(key=key, status="pending", detail="等待执行环境检查")
            for key in CHECK_LABELS
        ]

    def run_static_check(self) -> CheckResultViewModel:
        items = [parse_check_line(line) for line in STATIC_CHECK_LINES]
        diagnostics_lines = [f"{CHECK_LABELS.get(item.key, item.key)}: {item.detail}" for item in items]
        logs = [f"[CHECK] {line}" for line in STATIC_CHECK_LINES]
        return CheckResultViewModel(
            items=items,
            diagnostics="\n".join(diagnostics_lines),
            logs=logs,
        )
