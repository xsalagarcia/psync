import argparse
import asyncio
from pathlib import Path
from typing import Optional, NamedTuple

from psync import rsync_calls, directories


class ScriptArgs(NamedTuple):
    set_dest: Optional[Path] = None


def parse_args(args: Optional[list[str]] = None) -> ScriptArgs:
    parser = argparse.ArgumentParser()
    parser.add_argument("--set-dest", dest="set_dest", type=Path)
    parsed = parser.parse_args(args)
    return ScriptArgs(set_dest=parsed.set_dest)

async def cli_printer(queue: asyncio.Queue) -> None:
    while True:
        try:
            line = await queue.get()

            # Ignore None, we need the printer for all the synchronization tasks.
            if line is not None:
                print(line)
            queue.task_done()
        except asyncio.CancelledError:
            break

async def async_main():
    args = parse_args()

    if args.set_dest is not None:
        if args.set_dest.is_dir():
            directories.set_default_destination(destination=args.set_dest)
        else:
            print("Invalid destination path")

    queue = asyncio.Queue()

    printer_task = asyncio.create_task(cli_printer(queue=queue))

    # Run the coro that runs multiple async calls.
    await rsync_calls.sync_several(sources=directories.get_directories(),
                                   dst=directories.get_default_destination(),
                                   queue=queue)

    # Block until queue is empty (all messages have been processed).
    await queue.join()

    # Cancel the printer task
    printer_task.cancel()
    await printer_task


def main() -> None:

    asyncio.run(async_main())


