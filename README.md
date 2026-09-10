# Psync

This is a python rsync wrapper for rsync orders automation and simplification.

If needed, a database and GUI can be incorporated. 

At this time, just an entry script that takes folders to sync and sync with fav destination. So, edit $HOME/.psync files
according to `config.py` in order to set what folders should be sync and where.
- `$HOME/.psync/directories` Each directory in a different line (Sources). Absolute paths. Example in tests.
- `$HOME/.psync/default_destination` An absolute path where the files are going to be sync (Destination).
- `.exclude_rsync` These files at the root of each source or in subfolders. They are incorporated with `--filter=dir-merge ./exclude_rsync`,
so, the possible content is specified here `https://download.samba.org/pub/rsync/rsync.1#FILTER_RULES`. A little example at `tests`.

