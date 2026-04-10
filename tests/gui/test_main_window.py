from src.md_to_doc.gui.app import build_application


def test_build_application_returns_qapplication():
    app = build_application([])
    assert app.applicationName() == "Markdown 转 Word 工具"
