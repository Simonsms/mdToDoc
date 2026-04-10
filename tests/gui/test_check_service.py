from src.md_to_doc.gui.services.check_service import parse_check_line


def test_parse_check_line_maps_ok_result_to_success_status():
    item = parse_check_line("pandoc: OK - E:\\tools\\pandoc.exe")
    assert item.key == "pandoc"
    assert item.status == "success"
