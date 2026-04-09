from src.md_to_doc.reporter import ReportItem, format_exception_message


def test_report_item_preserves_stage_and_message():
    item = ReportItem(
        file_name="demo.md",
        stage="pandoc",
        status="ok",
        message="done",
    )

    assert item.stage == "pandoc"
    assert item.message == "done"


def test_format_exception_message_reads_called_process_error_stderr():
    import subprocess

    error = subprocess.CalledProcessError(
        1,
        ["pandoc"],
        stderr="output file is locked",
    )

    message = format_exception_message(error)

    assert message == "output file is locked"
