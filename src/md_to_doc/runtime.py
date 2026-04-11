import os
import sys
from pathlib import Path


APP_NAME = "mdToDoc"
CLI_EXECUTABLE_NAME = "mdToDoc-cli.exe" if os.name == "nt" else "mdToDoc-cli"


def is_frozen() -> bool:
    return bool(getattr(sys, "frozen", False))


def application_root() -> Path:
    if is_frozen():
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[2]


def resource_root() -> Path:
    if is_frozen():
        bundle_root = getattr(sys, "_MEIPASS", None)
        if bundle_root:
            return Path(bundle_root).resolve()
    return application_root()


def user_data_dir(app_name: str = APP_NAME) -> Path:
    appdata = os.environ.get("APPDATA")
    if appdata:
        return Path(appdata) / app_name
    return Path.home() / "AppData" / "Roaming" / app_name


def bundled_cli_executable_path(root: Path | None = None) -> Path:
    return (root or application_root()) / CLI_EXECUTABLE_NAME
