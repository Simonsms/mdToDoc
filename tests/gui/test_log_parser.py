from src.md_to_doc.gui.services.log_parser import parse_log_line


def test_parse_log_line_marks_error_lines():
    entry = parse_log_line("demo.md | pandoc | fail | template not found")
    assert entry.level == "error"
    assert "template not found" in entry.message


def test_parse_log_line_marks_success_lines():
    entry = parse_log_line("demo.md | pandoc | ok | converted")
    assert entry.level == "success"
    assert "converted" in entry.message


def test_parse_log_line_defaults_to_info():
    entry = parse_log_line("demo.md | pandoc | running")
    assert entry.level == "info"
    assert "running" in entry.message


def test_parse_log_line_does_not_misclassify_message_text():
    entry = parse_log_line("demo.md | pandoc | running | previous error cleared")
    assert entry.level == "info"
    assert "previous error cleared" in entry.message


def test_parse_log_line_parses_three_segment_fail_status():
    entry = parse_log_line("demo.md | pandoc | fail")
    assert entry.level == "error"
    assert entry.message == "demo.md | pandoc | fail"


def test_parse_log_line_parses_three_segment_ok_status():
    entry = parse_log_line("demo.md | pandoc | ok")
    assert entry.level == "success"
    assert entry.message == "demo.md | pandoc | ok"
