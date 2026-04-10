from src.md_to_doc.gui.services.check_service import CheckService


def test_check_service_initial_view_model_contains_five_pending_cards():
    view_model = CheckService().get_initial_view_model()
    assert len(view_model.items) == 5
    assert all(item.status == "pending" for item in view_model.items)
    assert all(item.title for item in view_model.items)


def test_check_service_run_check_returns_five_items_and_logs():
    result = CheckService().run_check()
    assert len(result.items) == 5
    assert len(result.logs) > 0
