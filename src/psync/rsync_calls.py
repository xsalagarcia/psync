import asyncio
from pathlib import Path
from typing import Iterable
from psync.config import config


async def run_rsync(src: Path, dst: Path, semaphore: asyncio.Semaphore, queue: asyncio.Queue, verbose: bool = True,
                    compress: bool = False, show_progress: bool = True, messages_prefix: str = "") -> None:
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

        process = await asyncio.create_subprocess_exec(*cmd, stdout=asyncio.subprocess.PIPE,
                                                       stderr=asyncio.subprocess.STDOUT)
        try:
            if show_progress:
                while True:
                    line = await process.stdout.readline()
                    if not line:
                        break
                    await queue.put(f"{messages_prefix}{line.decode().strip()}")

                await process.wait()
                if process.returncode == 0:
                    await queue.put(f"{messages_prefix}Sync finished successfully.")
                else:
                    await queue.put(f"{messages_prefix}Sync failed with return code {process.returncode}")


            else:
                # Await until process terminate.
                stdout, stderr = await process.communicate()  # https://docs.python.org/3/library/asyncio-subprocess.html#asyncio.subprocess.Process.communicate

                if process.returncode == 0:
                    await queue.put(f"{messages_prefix}SUCCESSFUL SYNC [{src.absolute()} -> {dst.absolute()}]**")
                else:
                    await queue.put(f"{messages_prefix}FAILURE [{src.absolute()} -> {dst.absolute()}]**")
                    await queue.put(f"{messages_prefix}Code {process.returncode}: {stderr.decode()}")

            await queue.put(None)
        except asyncio.CancelledError:
            await queue.put(f"{messages_prefix}Trying to terminate rsync process...")
            process.terminate()
            try:
                await asyncio.wait_for(process.wait(), timeout=5)
                await queue.put(f"{messages_prefix}Rsync process terminated successfully.")
                print(f"{messages_prefix}Rsync process terminated successfully.")
            except asyncio.TimeoutError:
                process.kill()
                await queue.put(f"{messages_prefix}Rsync process could not be terminated and was killed!")
                print(f"{messages_prefix}Rsync process could not be terminated and was killed!")
            raise


async def sync_several(sources: Iterable[Path], dst: Path, queue: asyncio.Queue, max_concurrent_jobs=3) -> None:
    """
    Run several synchronizations asynchronously. **Use a unique queue for messages.**
    :param sources: Several sources.
    :param dst: One destination.
    :param queue: Queue where the messages will be sent.
    :param max_concurrent_jobs: Maximum number of concurrent jobs.
    :return:
    """
    semaphore = asyncio.Semaphore(max_concurrent_jobs)

    async with asyncio.TaskGroup() as task_group:
        task_list: list[asyncio.Task] = [task_group.create_task(run_rsync(src=src,
                                                                          dst=dst,
                                                                          semaphore=semaphore,
                                                                          queue=queue,
                                                                          messages_prefix=f"[{src.name}]: "))
                                         for src in sources]

