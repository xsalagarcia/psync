import asyncio
import unittest
from psync import rsync_calls, main
from psync import directories

class TestRsyncCalls(unittest.TestCase):

    def test_rsync_several(self):

        main()
        #asyncio.run(rsync_calls.sync_several(directories.get_directories(),
        #                                     directories.get_default_destination()))

        # Manual check