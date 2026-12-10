This folder holds one era of Taylor's records, set aside when a new identity file was accepted over it.
Nothing here was deleted: the files were moved here as they were, and self.json and memory.json are byte copies
of how they stood just before. The app never loads anything in data/set_aside/.

SET_ASIDE.json lists what was moved (with checksums), what was kept for the new era, and which remembered facts were
held back because they were about the earlier Taylor rather than about you.

To bring this era back (stop serve.py first):
    python serve.py --put-back data/set_aside/her-20261208-140548-e03b7d94
That sets the current era aside the same way, puts these files back and the earlier identity file with them.
