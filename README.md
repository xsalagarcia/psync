# Psync

This is a python rsync wrapper for rsync orders automation and simplification.

## Persistence

There is no database, just some files taht can be edited with a text editor at `$HOME/.psync` directory,
according to `config.py` in order to set what folders should be sync and where.
- `$HOME/.psync/directories` Each directory in a different line (Sources). Absolute paths. Example in tests.
- `$HOME/.psync/default_destination` An absolute path where the files are going to be sync (Destination).

Additionaly `.exclude_rsync` files can be added at the root of each source directory or in their subdirectories. They are incorporated with `--filter=dir-merge ./exclude_rsync`,
so, the possible content is specified here `https://download.samba.org/pub/rsync/rsync.1#FILTER_RULES`. A little example at `tests`.

## Entry scripts

2 scripts are available (`pyproject.toml`):
- `psync`: A script that syncs all in `$HOME/.psync/directories` with `$HOME/.psync/default_destination`
  - use --set-dest="/some/dest/path" for setting/change default destination.
- `psync_tk`: A simple ttkbootstrap gui interface. A table is shown, firstly based in `$HOME/.psync/directories`.
But more directories can be added to the table, or deleted with secondary mouse button. Select directories on the table for sync.
A dialog for choosing a directory will be shown when sync selected is clicked, located at `$HOME/.psync/default_destination`.
Confirm or change it and sync.