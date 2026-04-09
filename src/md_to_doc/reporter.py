from dataclasses import dataclass


@dataclass(slots=True)
class ReportItem:
    file_name: str
    stage: str
    status: str
    message: str


def format_report_item(item: ReportItem) -> str:
    return f"{item.file_name} | {item.stage} | {item.status} | {item.message}"
