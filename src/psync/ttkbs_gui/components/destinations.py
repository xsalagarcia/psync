import asyncio
from pathlib import Path

import ttkbootstrap as ttk
import ttkbootstrap.constants as ttk_cons

from psync import directories, parse_args
from psync.ttkbs_gui.components.synchronization_window import SynchronizationWindow


class DestinationsFrame(ttk.Frame):
    def __init__(self, master, *args, **kwargs):
        super().__init__(master, *args, **kwargs)
        self.pack(fill=ttk_cons.BOTH, expand=ttk_cons.YES)

        dirs = [[dir.name, str(dir.absolute())] for dir in directories.get_directories()]
        self.table = ttk.widgets.Tableview(
            self,
            coldata=["Directory Name", "Directory Path"],
            rowdata=dirs,
            bootstyle="primary",
            #disable_right_click=True
        ).pack(fill="both", expand=True, padx=10, pady=10)
        for row in self.table.get_rows():
            row.view.bind('<Button-3>', self._show_table_context_menu)

        #self.table.view.bind("<Button-3>", self._show_table_context_menu)

        buttons_frame = ttk.Frame(self).pack(side="top")
        button = ttk.Button(buttons_frame, text="Add new", command=self._add_src_path).pack(side="left", padx=5, pady=5)
        button = ttk.Button(buttons_frame, text="Select All", command=self._select_all).pack(side="left", padx=5, pady=5)
        button = ttk.Button(buttons_frame, text="Sync selected", command=self._sync_selected).pack(side="left", padx=5, pady=5)


        # Select 2nd element
        # children = table.view.get_children()
        # table.view.selection_set(children[2])


        #table.view.selection_add(table.get_row(index=1))

    def _select_all(self):
        self.table.view.selection_set(self.table.view.get_children())

    def _sync_selected(self):
        selection = self.table.get_rows(selected=True)

        dst = ttk.Querybox.get_directory(self,
                                         initialdir=directories.get_default_destination() if directories.get_default_destination().is_dir() else Path.home(),
                                         title="Select Destination",
                                         mustexist=True,
                                         allow_create=True)

        if dst is None:
            return

        wins = list()
        semaphore = asyncio.Semaphore(3)
        for selected in selection:
            win = SynchronizationWindow(master=self.master, src=Path(selected.values[1]),
                                        dst=Path(dst), semaphore=semaphore)
            #win = ttk.Toplevel(master=self.master, title=selected.values[0])
            wins.append(win)

    def _show_table_context_menu(self, event):

        row_index = self.table.view.identify_row(event.y)
        if row_index is None or row_index == "":
            return


        dir_name = self.table.get_row(iid=row_index).values[0]

        def delete_option():
            self.table.delete_row(iid=row_index)
            # TODO -> update directories file
            destroy_menu()

        context_menu = ttk.Menu(self, tearoff=False, takefocus=True)
        context_menu.add_command(label=f"Delete  {dir_name}", command=delete_option)
        context_menu.bind("<Escape>", lambda e: context_menu.destroy())


        def destroy_menu():
            context_menu.destroy()
            self.master.unbind("<FocusIn>")

        def on_focus_in(event):
            if event.widget is not context_menu:
                destroy_menu()

        self.master.bind(
            "<FocusIn>",
            on_focus_in,
            add="+",
        )



        try:
            context_menu.tk_popup(event.x_root, event.y_root,)
        finally:
            context_menu.grab_release()

    def _add_src_path(self):
        path = ttk.Querybox.get_directory()
        if path is not None and Path(path).is_dir():
            path_obj = Path(path)
            self.table.insert_row(values=[path_obj.name, str(path_obj.absolute())])