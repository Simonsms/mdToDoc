from pathlib import Path

from src.md_to_doc.gui.models import ConversionRequest
from src.md_to_doc.gui.services.conversion_service import ConversionService
from src.md_to_doc.gui.services.conversion_service import ConversionRunResult
from src.md_to_doc.gui.services.conversion_service import parse_conversion_line
from src.md_to_doc.gui.services.process_runner import ProcessRunResult


def test_parse_conversion_line_marks_successful_file():
    item = parse_conversion_line("demo.md | convert | ok | E:\\out\\demo.docx")
    assert item.file_name == "demo.md"
    assert item.status == "success"


def test_parse_conversion_line_marks_running_file():
    item = parse_conversion_line("demo.md | convert | running | 开始处理")
    assert item.file_name == "demo.md"
    assert item.status == "running"


class FakeProcessRunner:
    def __init__(self, result: ProcessRunResult) -> None:
        self._result = result
        self.requests = []

    def run(self, request):
        self.requests.append(request)
        return self._result


class FakeStreamingProcessRunner:
    def __init__(self) -> None:
        self.requests = []
        self.cancel_called = False

    def start(self, request, on_stdout_line, on_stderr_line, on_finished):
        self.requests.append(request)
        on_stdout_line("demo.md | convert | running | 开始处理")
        on_stdout_line("demo.md | convert | ok | E:\\out\\demo.docx")
        on_stdout_line("raw info line")
        on_stderr_line("stderr line")
        on_finished(0)

    def cancel(self):
        self.cancel_called = True
        return True


def test_conversion_service_runs_cli_and_collects_updates(tmp_path):
    runner = FakeProcessRunner(
        ProcessRunResult(
            exit_code=0,
            stdout_lines=[
                "demo.md | convert | ok | E:\\out\\demo.docx",
                "raw info line",
            ],
            stderr_lines=["stderr line"],
        )
    )
    service = ConversionService(
        process_runner=runner,
        python_executable="E:/python/python.exe",
        project_root=Path(tmp_path),
    )
    request = ConversionRequest(
        mode="directory",
        source_path="E:/docs",
        template_path="E:/tpl/template.docx",
        output_path="E:/out",
        recursive=True,
        keep_intermediate=True,
        disable_word_postprocess=False,
        config_path=None,
    )

    result = service.run(request)

    assert runner.requests[0].command[:3] == [
        "E:/python/python.exe",
        "-u",
        str(Path(tmp_path) / "main.py"),
    ]
    assert runner.requests[0].command[3] == "convert"
    assert "--recursive" in runner.requests[0].command
    assert "--keep-intermediate" in runner.requests[0].command
    assert result.exit_code == 0
    assert len(result.updates) == 1
    assert result.updates[0].file_name == "demo.md"
    assert result.updates[0].status == "success"
    assert [entry.raw_line for entry in result.logs] == [
        "demo.md | convert | ok | E:\\out\\demo.docx",
        "raw info line",
        "stderr line",
    ]


def test_conversion_service_streams_logs_updates_and_finished_result(tmp_path):
    runner = FakeStreamingProcessRunner()
    service = ConversionService(
        process_runner=runner,
        python_executable="E:/python/python.exe",
        project_root=Path(tmp_path),
    )
    request = ConversionRequest(
        mode="directory",
        source_path="E:/docs",
        template_path="E:/tpl/template.docx",
        output_path="E:/out",
        recursive=True,
        keep_intermediate=False,
        disable_word_postprocess=False,
        config_path=None,
    )
    seen_logs = []
    seen_updates = []
    captured_result = []

    service.start(
        request,
        on_log=seen_logs.append,
        on_update=seen_updates.append,
        on_finished=captured_result.append,
    )

    assert runner.requests[0].command[:3] == [
        "E:/python/python.exe",
        "-u",
        str(Path(tmp_path) / "main.py"),
    ]
    assert runner.requests[0].command[3] == "convert"
    assert seen_logs == [
        "demo.md | convert | running | 开始处理",
        "demo.md | convert | ok | E:\\out\\demo.docx",
        "raw info line",
        "stderr line",
    ]
    assert len(seen_updates) == 2
    assert seen_updates[0].status == "running"
    assert seen_updates[0].file_name == "demo.md"
    assert seen_updates[1].status == "success"
    assert len(captured_result) == 1
    assert isinstance(captured_result[0], ConversionRunResult)
    assert captured_result[0].exit_code == 0
    assert captured_result[0].raw_lines == seen_logs


def test_conversion_service_cancel_delegates_to_process_runner(tmp_path):
    runner = FakeStreamingProcessRunner()
    service = ConversionService(
        process_runner=runner,
        python_executable="E:/python/python.exe",
        project_root=Path(tmp_path),
    )

    assert service.cancel() is True
    assert runner.cancel_called is True


def test_conversion_service_uses_bundled_cli_executable_when_frozen(tmp_path, monkeypatch):
    runner = FakeProcessRunner(
        ProcessRunResult(
            exit_code=0,
            stdout_lines=[],
            stderr_lines=[],
        )
    )
    monkeypatch.setattr(
        "src.md_to_doc.gui.services.conversion_service.is_frozen_runtime",
        lambda: True,
    )

    service = ConversionService(
        process_runner=runner,
        python_executable="E:/python/python.exe",
        project_root=Path(tmp_path),
    )
    request = ConversionRequest(
        mode="single_file",
        source_path="E:/docs/demo.md",
        template_path="E:/tpl/template.docx",
        output_path="E:/out",
        recursive=False,
        keep_intermediate=False,
        disable_word_postprocess=False,
        config_path=None,
    )

    service.run(request)

    assert runner.requests[0].command[0] == str(Path(tmp_path) / "mdToDoc-cli.exe")
    assert runner.requests[0].command[1] == "convert"
