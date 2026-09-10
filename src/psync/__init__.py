import asyncio
from typing import Optional, NamedTuple

from psync import rsync_calls, directories


class ScriptArgs(NamedTuple):
    pass


def parse_args(args: Optional[list[str]] = None) -> ScriptArgs:
    return ScriptArgs()

def main() -> None:
    args = parse_args()
    asyncio.run(rsync_calls.sync_several(directories.get_directories(),
                                         directories.get_default_destination()))

