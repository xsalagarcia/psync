import asyncio
import threading
from typing import Coroutine

import ttkbootstrap as ttk

from psync.ttkbs_gui.components.destinations import DestinationsFrame


class TtkAsyncApp(ttk.App):
    """
    Top level widget for ttkbootstrap app with async support.

    - ``async_tasks_queue`` property for enqueuing async tasks.

    - ``async_loop`` An event loop that belongs to a daemon thread. Use like ``future = run_coroutine_threadsafe(coro, tkinter_async_app.loop)``
    """

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)

        self.async_tasks_queue = asyncio.Queue()
        """Queue for async tasks."""

        self.async_loop = asyncio.new_event_loop()
        """Event loop for asynchronous tasks."""

        self.daemon_for_async_tasks = threading.Thread(target=self._async_worker_target, daemon=True)
        """Daemon thread for asynchronous tasks."""
        self.daemon_for_async_tasks.start()

        self.title("Psync")

        # Register the window close handler
        self.on_close(callback=self.on_close_)


        # Components

        DestinationsFrame(master=self,).pack(side="top", fill="x")

    def run_coroutine(self, coro: Coroutine) -> asyncio.Future:
        """
        Run a coroutine in a separate dedicated thread.
        :param coro:
        :return:
        """
        #self.async_loop.call_soon_threadsafe(self.async_loop.create_task(coro))
        return asyncio.run_coroutine_threadsafe(coro, self.async_loop)

    def _async_worker_target(self) -> None:
        """
        Worker target for asynchronous tasks. Set self.async_loop as the own event loop for the deamon worker thread.
        :return:
        """
        asyncio.set_event_loop(self.async_loop)
        self.async_loop.run_forever()

    def on_close_(self):
        """
        Called when the app is closed.
        Gracefully wait for remaining async tasks to complete.
        :return:
        """

        # If a processPool is set, it should be shutdown here.

        async def _shutdown():
            """
            Await all running tasks to complete.
            :return:
            """
            async_tasks = [t for t in asyncio.all_tasks(self.async_loop) if t is not asyncio.current_task(self.async_loop)]
            if async_tasks:
                await asyncio.gather(*async_tasks, return_exceptions=True)

        future = asyncio.run_coroutine_threadsafe(_shutdown(), self.async_loop)
        try:
            future.result(timeout=30)
        except Exception as e:
            print(f"Error during async shutdown: {e}")
        finally:
            self.async_loop.call_soon_threadsafe(self.async_loop.stop)

        self.daemon_for_async_tasks.join(timeout=5)
        # self.destroy() <- Do not call destroy, instead, return True
        return True

def main():
    app = TtkAsyncApp(theme="bootstrap-dark")
    app.mainloop()

if __name__ == "__main__":
    main()