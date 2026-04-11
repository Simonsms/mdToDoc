from dataclasses import dataclass
from pathlib import Path

from src.md_to_doc.environment import CheckResult, project_root, run_checks
from src.md_to_doc.paths import build_default_config_path


CHECK_LABELS: dict[str, str] = {
    "pandoc": "PANDOC 核心",
    "word_com": "MICROSOFT WORD COM 接口",
    "mermaid": "MERMAID CLI 渲染器",
    "template": "全局模板路径",
    "config": "配置文件状态",
}

RESULT_KEY_MAP: dict[str, str] = {
    "pandoc": "pandoc",
    "word-com": "word_com",
    "mermaid-cli": "mermaid",
    "template": "template",
    "config": "config",
}


@dataclass(slots=True)
class CheckItemViewModel:
    key: str
    status: str
    detail: str


@dataclass(slots=True)
class CheckStaticItemViewModel:
    key: str
    title: str
    status: str
    detail: str


@dataclass(slots=True)
class CheckInitialViewModel:
    items: list[CheckStaticItemViewModel]


@dataclass(slots=True)
class CheckResultViewModel:
    items: list[CheckItemViewModel]
    diagnostics: str
    logs: list[str]


class CheckService:
    def get_initial_view_model(self) -> CheckInitialViewModel:
        return CheckInitialViewModel(
            items=[
                CheckStaticItemViewModel(
                    key=key,
                    title=title,
                    status="pending",
                    detail="等待执行环境检查",
                )
                for key, title in CHECK_LABELS.items()
            ]
        )

    def run_check(self) -> CheckResultViewModel:
        results = run_checks(
            template_path=self._default_template_path(),
            config_path=self._default_config_path(),
        )

        items = [self._build_item(result) for result in results]
        diagnostics_lines = [
            f"{CHECK_LABELS.get(item.key, item.key)}: {item.detail}" for item in items
        ]
        logs = [self._build_log_line(result) for result in results]
        return CheckResultViewModel(
            items=items,
            diagnostics="\n".join(diagnostics_lines),
            logs=logs,
        )

    def _build_item(self, result: CheckResult) -> CheckItemViewModel:
        key = RESULT_KEY_MAP.get(result.name, result.name.replace("-", "_"))
        return CheckItemViewModel(
            key=key,
            status=self._build_status(result),
            detail=self._build_detail(result),
        )

    @staticmethod
    def _build_status(result: CheckResult) -> str:
        if result.ok:
            return "success"
        if not result.required:
            return "warning"
        return "failed"

    @staticmethod
    def _build_log_line(result: CheckResult) -> str:
        status = "OK" if result.ok else "FAIL"
        return f"[CHECK] {result.name}: {status} - {result.detail}"

    @staticmethod
    def _build_detail(result: CheckResult) -> str:
        status = "OK" if result.ok else "FAILED"
        return f"{status} - {result.detail}"

    @staticmethod
    def _default_template_path() -> Path | None:
        candidate = project_root() / "docTemplate" / "template.docx"
        return candidate if candidate.exists() else None

    @staticmethod
    def _default_config_path() -> Path | None:
        candidate = build_default_config_path(project_root())
        return candidate if candidate.exists() else None
