import os
import shutil
from pathlib import Path


def _appdata_dir() -> Path:
    base = os.environ.get("APPDATA") or os.path.expanduser("~")
    return Path(base) / "CopilotCLIAssistant"


def kb_path() -> Path:
    return _appdata_dir() / "commands.json"


def kb_exists() -> bool:
    return kb_path().exists()


def save_kb(src: str) -> Path:
    """Copy *src* into the AppData folder and return the stored path."""
    dest = kb_path()
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dest)
    return dest


def delete_kb() -> None:
    p = kb_path()
    if p.exists():
        p.unlink()
