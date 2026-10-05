import asyncio
from pathlib import Path

import ttkbootstrap as ttk

from psync.rsync_calls import run_rsync


class SynchronizationWindow(ttk.Toplevel):
    def __init__(self, master, src: Path, dst: Path, semaphore: asyncio.Semaphore, *args, **kwargs):

        super().__init__(master=master, title=src.name, *args, **kwargs)

        self.log = ttk.ScrolledText(self, auto_hide=True, padding=10).pack(expand=True, fill="both")
        self.log.text.configure(state="disabled")  # Not editable for the user.
        self.stop_button = ttk.Button(master=self, text="Stop", command=self._stop_task).pack()

        queue = asyncio.Queue()
        def check_queue():
            """
            Check if there is any message, get and publish at log.
            :return:
            """
            finished = False
            try:
                while True:
                    message = queue.get_nowait()
                    if message is not None:
                        # Just put the message at log.
                        self.log.text.configure(state="normal")  # Necessary for inserting.
                        self.log.text.insert("end", f"{message}\n")
                        self.log.text.configure(state="disabled")
                        self.log.text.see("end")
                    else:
                        finished = True
                    queue.task_done()
            except asyncio.QueueEmpty:
                pass
            if not finished:
                self.after(100, check_queue)
            else:
                self.stop_button.config(text="OK")
                self.stop_button.state(["!disabled"])


        self.future_task: asyncio.Future = self.master.run_coroutine(run_rsync(src=src, dst=dst, semaphore=semaphore, queue=queue))
        self.after(100, check_queue)
        self.future_task.add_done_callback(lambda f: print("task is done and some notification could be sent."))



    def _stop_task(self):
        self.future_task.cancel()
        self.stop_button.state(["disabled"])
        if self.stop_button.cget("text") == "OK":
            self.destroy()
