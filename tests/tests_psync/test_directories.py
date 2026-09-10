import unittest
from pathlib import Path

from psync import directories
from psync.config import config


class TestDirectories(unittest.TestCase):
    def test_set_directories(self) -> None:
        directories.set_directories([directory for directory in Path(__file__).parent.parent.iterdir()
                                     if directory.name.startswith("folder_to_sync")])

    def test_get_directories(self) -> None:
        dirs = directories.get_directories()
        self.assertEqual(len(dirs), 3)
        for directory in dirs:
            self.assertTrue(directory.is_dir())
            self.assertTrue(directory.name.startswith("folder_to_sync"))
        self.assertTrue(len(set(dirs)), 3)

    def test_set_default_destination(self):
        def_dest = Path(__file__).parent.parent.joinpath("default_destination_folder")
        directories.set_default_destination(def_dest)
        self.assertTrue(config.default_destination_file_path.is_file())
        self.assertEqual(config.default_destination_file_path.read_text(), str(def_dest.resolve()))


