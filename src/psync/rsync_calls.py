import asyncio
from pathlib import Path
from typing import Iterable
from psync.config import config


async def sync_several(sources: Iterable[Path], dst: Path, max_concurrent_jobs=3) -> None:
    semaphore = asyncio.Semaphore(max_concurrent_jobs)

    async def run_rsync(src: Path, dst: Path, verbose: bool = True,
                        compress: bool = False, show_progress: bool = True) -> None:
        async with semaphore:
            cmd = ["rsync",
                   "-a",
                   "--delete",
                   "--delete-excluded",  # --delete-excluded, if a file was sync but after was excluded will be deleted.
                   f"--filter=dir-merge ./{config.exclude_file_pattern}"]

            if verbose:
                cmd.append("--verbose")

            if compress:
                cmd.append("--compress")

            cmd.append(str(src.resolve()))
            cmd.append(str(dst.resolve()))

            process = await asyncio.create_subprocess_exec(*cmd, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT)

            if show_progress:
                while True:
                    line = await process.stdout.readline()
                    if not line:
                        break
                    print(f"[{src.name}]: {line.decode().strip()}")

                await process.wait()
                if process.returncode == 0:
                    print(f"[Sync {src.resolve()}] Finished successfully.")
                else:
                    print(f"[Sync {src.resolve()}] Failed with return code {process.returncode}")


            else:
                stdout, stderr = await process.communicate()

                if process.returncode == 0:
                    print(f"**SUCCESSFUL SYNC [{src.absolute()} -> {dst.absolute()}]**")
                else:
                    print(f"**FAILURE [{src.absolute()} -> {dst.absolute()}]**")
                    print(f"Code {process.returncode}: {stderr.decode()}")


    async with asyncio.TaskGroup() as task_group:
        task_list: list[asyncio.Task] = [task_group.create_task(run_rsync(src=src,
                                                                          dst=dst))
                                         for src in sources]


def sync_several_with_asyncio(sources: Iterable[Path], dst: Path, max_concurrent_jobs=3) -> None:
    asyncio.run(sync_several(sources, dst, max_concurrent_jobs))