import subprocess

import src.md_to_doc.gui.services.process_runner as process_runner_module
from src.md_to_doc.gui.services.process_runner import ProcessRunRequest, ProcessRunner


def test_process_runner_executes_command_and_splits_output(monkeypatch):
    captured = {}

    def fake_run(command, cwd, env, text, capture_output, check, encoding, errors):
        captured["command"] = command
        captured["cwd"] = cwd
        captured["env"] = env
        captured["text"] = text
        captured["capture_output"] = capture_output
        captured["check"] = check
        captured["encoding"] = encoding
        captured["errors"] = errors
        return subprocess.CompletedProcess(
            args=command,
            returncode=0,
            stdout="line1\nline2\n",
            stderr="err1\n",
        )

    monkeypatch.setattr(subprocess, "run", fake_run)

    result = ProcessRunner().run(
        ProcessRunRequest(
            command=["python", "main.py"],
            working_directory="E:/md_doc",
            environment={"GUI_TEST": "1"},
        )
    )

    assert captured["command"] == ["python", "main.py"]
    assert captured["cwd"] == "E:/md_doc"
    assert captured["env"]["GUI_TEST"] == "1"
    assert captured["env"]["PYTHONIOENCODING"] == "utf-8"
    assert captured["env"]["PYTHONUTF8"] == "1"
    assert captured["text"] is True
    assert captured["capture_output"] is True
    assert captured["check"] is False
    assert captured["encoding"] == "utf-8"
    assert captured["errors"] == "replace"
    assert result.exit_code == 0
    assert result.stdout_lines == ["line1", "line2"]
    assert result.stderr_lines == ["err1"]


class FakeSignal:
    def __init__(self) -> None:
        self._callbacks = []

    def connect(self, callback) -> None:
        self._callbacks.append(callback)

    def emit(self, *args) -> None:
        for callback in list(self._callbacks):
            callback(*args)


class FakeByteArray:
    def __init__(self, text: str) -> None:
        self._text = text

    def data(self) -> bytes:
        return self._text.encode("utf-8")


class FakeProcessEnvironment:
    @staticmethod
    def systemEnvironment():
        return FakeProcessEnvironment()

    def __init__(self) -> None:
        self.values = {}

    def insert(self, key: str, value: str) -> None:
        self.values[key] = value


class FakeQProcess:
    created = []
    NotRunning = 0
    Starting = 1
    Running = 2

    def __init__(self, _parent=None) -> None:
        type(self).created.append(self)
        self.readyReadStandardOutput = FakeSignal()
        self.readyReadStandardError = FakeSignal()
        self.finished = FakeSignal()
        self._stdout = ""
        self._stderr = ""
        self._state = self.NotRunning
        self.started_program = None
        self.started_arguments = None
        self.working_directory = None
        self.environment = None
        self.kill_called = False
        self.wait_timeout = None

    def setWorkingDirectory(self, path: str) -> None:
        self.working_directory = path

    def setProcessEnvironment(self, environment) -> None:
        self.environment = environment

    def start(self, program: str, arguments: list[str]) -> None:
        self.started_program = program
        self.started_arguments = arguments
        self._state = self.Running

    def state(self) -> int:
        return self._state

    def kill(self) -> None:
        self.kill_called = True
        self._state = self.NotRunning

    def waitForFinished(self, timeout: int) -> bool:
        self.wait_timeout = timeout
        return True

    def readAllStandardOutput(self):
        text = self._stdout
        self._stdout = ""
        return FakeByteArray(text)

    def readAllStandardError(self):
        text = self._stderr
        self._stderr = ""
        return FakeByteArray(text)

    def emit_stdout(self, text: str) -> None:
        self._stdout += text
        self.readyReadStandardOutput.emit()

    def emit_stderr(self, text: str) -> None:
        self._stderr += text
        self.readyReadStandardError.emit()

    def emit_finished(self, exit_code: int) -> None:
        self._state = self.NotRunning
        self.finished.emit(exit_code, 0)


def test_process_runner_start_streams_stdout_stderr_and_supports_cancel(monkeypatch):
    FakeQProcess.created = []
    monkeypatch.setattr(process_runner_module, "QProcess", FakeQProcess)
    monkeypatch.setattr(
        process_runner_module, "QProcessEnvironment", FakeProcessEnvironment
    )

    runner = ProcessRunner()
    stdout_lines = []
    stderr_lines = []
    finished_codes = []

    runner.start(
        ProcessRunRequest(
            command=["python", "main.py", "convert"],
            working_directory="E:/md_doc",
            environment={"GUI_TEST": "1"},
        ),
        on_stdout_line=stdout_lines.append,
        on_stderr_line=stderr_lines.append,
        on_finished=finished_codes.append,
    )

    process = FakeQProcess.created[0]
    assert process.started_program == "python"
    assert process.started_arguments == ["main.py", "convert"]
    assert process.working_directory == "E:/md_doc"
    assert process.environment.values["GUI_TEST"] == "1"
    assert process.environment.values["PYTHONIOENCODING"] == "utf-8"
    assert process.environment.values["PYTHONUTF8"] == "1"

    process.emit_stdout("line1\nline2\npartial")
    process.emit_stdout("3\n")
    process.emit_stderr("err1\n")
    assert runner.cancel() is True
    assert process.kill_called is True
    assert process.wait_timeout == 3000
    process.emit_finished(0)

    assert stdout_lines == ["line1", "line2", "partial3"]
    assert stderr_lines == ["err1"]
    assert finished_codes == [0]
