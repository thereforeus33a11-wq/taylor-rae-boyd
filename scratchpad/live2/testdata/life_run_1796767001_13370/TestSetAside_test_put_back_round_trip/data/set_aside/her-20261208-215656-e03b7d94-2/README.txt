This folder holds one era of Taylor's records, set aside when a new identity file was accepted over it.
Nothing here was deleted: the files were moved here as they were, and self.json and memory.json are byte copies
of how they stood just before. The app never loads anything in data/set_aside/.

SET_ASIDE.json lists what was moved (with checksums), what was kept for the new era, and which remembered facts were
held back because they may be about the earlier Taylor rather than about you (both lists are below too). A held-back
fact is still in the memory.json copy here; if it was about you, just tell him again.

To bring this era back (stop serve.py first):
    python serve.py --put-back data/set_aside/her-20261208-215656-e03b7d94-2
That sets the current era aside the same way, puts these files back and the earlier identity file with them. The
files come back as they were, with two small additions: diary.jsonl gets one line at its end recording the put-back,
and self.json gets a note of the put-back in its identity history and the list of eras set aside.

Kept for the new era (about you):
  your name: Sam
  - works nights at a hospital
  - her sister lives in Austin
  - Mia: their sister

Held back (in this folder only, never loaded):
  - Taylor promised to fix their bike
  - I'm saving for a seat
  - likes it when I call them sugar
  - Mia: loves my pecan pie
  - Taylor: x
  - Dad: taught me to drive
