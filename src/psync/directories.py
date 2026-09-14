"""
Manages directories.
"""
from pathlib import Path

from psync.config import config


def get_directories() -> list[Path]:
    return [Path(path) for path in config.directories_file_path.read_text(encoding="utf-8").splitlines()
            if not (path.strip().startswith("#") or path.strip() == "")]

def set_directories(directories: list[Path]) -> None:
    #config.directories_file_path.write_text((str(directories)), encoding="utf-8")
    with open(config.directories_file_path, "w", encoding="utf-8") as f:
        f.writelines(f"{directory.resolve()}\n" for directory in directories)

def set_default_destination(destination: Path) -> None:
    config.default_destination_file_path.write_text(str(destination.resolve()), encoding="utf-8")

def get_default_destination() -> Path:
    return Path(config.default_destination_file_path.read_text(encoding="utf-8"))
