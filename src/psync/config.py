"""
Config module, app settings here.
"""
import sys
from pathlib import Path


class _Config:
    def __init__(self) -> None:
        if "unittest" not in sys.modules:
            Path.home().joinpath(".psync").mkdir(parents=True, exist_ok=True)

        self.psync_path = Path.home().joinpath(".psync") if "unittest" not in sys.modules \
            else Path(__file__).parent.parent.parent.joinpath("tests")
        """User directory where data is stored"""

        self.directories_file_path = self.psync_path.joinpath("directories")
        """File in a user directory where directories to sync are stored."""

        self.default_destination_file_path = self.psync_path.joinpath("default_destination")
        """A file with default (favourite) destination."""

        self.exclude_file_pattern = ".exclude_rsync"
        """This file is used as f"--filter=dir-merge ./{config.exclude_file_pattern}" always"""


config = _Config()