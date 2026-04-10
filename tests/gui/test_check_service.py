from src.md_to_doc.gui.services.check_service import CheckService, parse_check_line


def test_parse_check_line_maps_ok_result_to_success_status():
    item = parse_check_line("pandoc: OK - E:\\tools\\pandoc.exe")
    assert item.key == "pandoc"
    assert item.status == "success"


def test_parse_check_line_maps_failed_result_to_failed_status():
    item = parse_check_line("vsto: FAILED - missing runtime")
    assert item.key == "vsto"
    assert item.status == "failed"


def test_check_service_run_check_returns_five_items_and_logs():
    result = CheckService().run_check()
    assert len(result.items) == 5
    assert len(result.logs) > 0
