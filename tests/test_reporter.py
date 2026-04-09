from src.md_to_doc.reporter import ReportItem


def test_report_item_preserves_stage_and_message():
    item = ReportItem(
        file_name="demo.md",
        stage="pandoc",
        status="ok",
        message="done",
    )

    assert item.stage == "pandoc"
    assert item.message == "done"
