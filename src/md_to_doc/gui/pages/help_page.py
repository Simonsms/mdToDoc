from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout, QWidget

from ..widgets.page_header import PageHeader


class HelpPage(QWidget):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("pageSurface")
        self._header = PageHeader(
            title="使用说明",
            subtitle="保留最关键的操作路径，方便验收时快速自检。",
            parent=self,
        )

        sections = [
            (
                "单文件转换",
                "选择单个 Markdown 文件，指定模板和输出目录后直接执行。",
            ),
            (
                "批量目录转换",
                "切换到目录模式后，可递归扫描子目录，并按源目录结构输出 docx。",
            ),
            (
                "环境检查",
                "先确认 Pandoc、Word COM、模板和配置文件状态，再开始转换。",
            ),
            (
                "常见问题",
                "目录转换会自动过滤 .tmp 文件夹；实时日志和文件状态会逐项刷新。",
            ),
            (
                "CLI 命令",
                "python main.py convert --input demo.md --output output --template docTemplate/template.docx",
            ),
        ]

        content_card = QFrame(self)
        content_card.setObjectName("pageCard")
        content_layout = QVBoxLayout(content_card)
        content_layout.setContentsMargins(18, 18, 18, 18)
        content_layout.setSpacing(14)

        for title_text, body_text in sections:
            title = QLabel(title_text, content_card)
            title.setObjectName("sectionTitle")
            body = QLabel(body_text, content_card)
            body.setObjectName("helpBody")
            body.setWordWrap(True)
            content_layout.addWidget(title)
            content_layout.addWidget(body)

        content_layout.addStretch(1)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 18, 24, 24)
        layout.setSpacing(18)
        layout.addWidget(self._header)
        layout.addWidget(content_card, 1)
