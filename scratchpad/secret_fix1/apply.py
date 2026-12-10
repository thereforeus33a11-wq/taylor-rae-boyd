import sys
D = '/tmp/claude-0/-home-user-kyoko-agent/92ef3f2d-a1a1-5b02-b499-03009080fbe7/scratchpad/secret/'

def apply(path, edits):
    p = D + path
    s = open(p, encoding='utf-8').read()
    for old, new in edits:
        n = s.count(old)
        if n != 1:
            sys.exit('%s: %d hits for %r' % (path, n, old[:80]))
        s = s.replace(old, new)
    open(p, 'w', encoding='utf-8').write(s)
    print('ok', path, len(edits))

spec = [
# S1 §0 choke point in (SHOULD) + minor hold
("""  past it, the newest secret and every secret the matcher ties to the turn carry their full text and the rest their
  first sentence (§1.1). No secret is ever refused for the count on file or left out of the block for its size. A
""",
"""  past it, the newest secret and every secret the matcher ties to the turn carry their full text, and the rest their
  first sentence, or their full text as the budget allows (§1.1). No secret is ever refused for the count on file or
  left out of the block for its size (the minor hold, §4, is unchanged). A
"""),
# S2 §1 He always knows it (MUST)
("""Every secret's frame is in
  every block; its full text""",
"""Every secret's frame is in
  every block, never left out for its size or count (the minor hold, §4, is unchanged); its full text"""),
# S3 §1.1 under the example (MUST)
("""below). Every item on file has its numbered line and its `told` line in every block.
""",
"""below). Every item on file has its numbered line and its `told` line in every block, except an item the minor hold
keeps out of that call (§4).
"""),
# S4 §1.1 size and count
("""  on file. Nothing is refused for the count and nothing on file is ever dropped from the block for its size or count.
""",
"""  on file. Nothing is refused for the count and nothing on file is ever dropped from the block for its size or count
  (the minor hold, §4, is unchanged).
"""),
# S5 whole-short (SHOULD)
("""An item whose first sentence is its whole
  text is **whole-short**: it always carries its full text, at no extra cost. An item **carrying its first sentence**""",
"""An item is **whole-short** when
  its first sentence is its whole text, or when its full text is no longer than its first-sentence form (both counted
  in chars as they would stand in the block: the `“<text>”` line or lines against the `“<first sentence>” …` line plus
  the fixed line below, indentation and line breaks included; so a text like `I love him. A lot.` is whole-short). A
  whole-short item always carries its full text, which never costs more than its first-sentence form would. An item
  **carrying its first sentence**"""),
# S6 touched, keyed replies only (SHOULD)
("""    spoken text) in his last 3 streamed replies (E), which `alive/secret.py` keeps in memory only, never on disk, in a log or on any
    frame; a serve.py restart empties it.
""",
"""    spoken text) in his last 3 streamed replies on calls that carried the mind key (E), which `alive/secret.py` keeps
    in memory only, never on disk, in a log or on any frame; a serve.py restart empties it. A streamed reply on a call
    without the key (an unpaired page, a crafted local caller; SecretStream runs on those too, §5.4) is not recorded
    and pushes no reply out of the last 3.
"""),
# S7 §4 budget's context
("""  `stats.lastWords` through `load_memory`, and the in-memory set of item ids SecretStream matched in his last 3
  streamed replies. It runs""",
"""  `stats.lastWords` through `load_memory`, and the in-memory set of item ids SecretStream matched in his last 3
  streamed replies on calls that carried the mind key (§5.4). It runs"""),
# S8 §5.3 rule (a) restricted (SHOULD)
("""  - (a) a clitic base followed by `m` (after `i` only), `s`, `d`, `ve`, `ll` or `re`: `im`, `youre`, `theyd`,
    `whos`, `wheres`, `thatll`, `heres`, `shes`. The clitic bases are `i`, `you`, `he`, `she`, `it`, `we`, `they`,
    `yall`, `who`, `what`, `where`, `when`, `why`, `how`, `that`, `this`, `there`, `here`, `everyone`, `everybody`,
    `someone`, `somebody`, `nobody`, `one` and `let`;
""",
"""  - (a) a clitic base followed by a suffix it takes in English contractions: `im`, `youre`, `theyd`, `whos`,
    `wheres`, `thatll`, `heres`, `shes`. The clitic bases are `i`, `you`, `he`, `she`, `it`, `we`, `they`,
    `yall`, `who`, `what`, `where`, `when`, `why`, `how`, `that`, `this`, `there`, `here`, `everyone`, `everybody`,
    `someone`, `somebody`, `nobody`, `one` and `let`. The suffixes go only where English contracts them: `m` after
    `i` only; `re` and `ve` after `you`, `we`, `they`, `yall`, `who`, `what`, `where`, `when`, `why`, `how`, `there`
    and `here` (`ve` after `i` too); `s` after every base but `i`, `you`, `we`, `they` and `yall`; `d` and `ll` after
    every base but `let`, which takes `s` only. So the rule never makes a real word stop by accident: `is` (`i` + `s`),
    `ire` (`i` + `re`) and `here` (`he` + `re`) are never generated;
"""),
# S9 §5.3 (b) won't (SHOULD)
("""    `oughtnt`, `darent`, `aint`, and `won't`, whose folded form is `wont` (below);
""",
"""    `oughtnt`, `darent` and `aint`. `won't` folds to `wont`, which is not stop: it stays the word it spells
    (`FOLD_WORDS`, below);
"""),
# S10 FOLD_WORDS gains ones, note on I'll/I'd/won't
("""  (won't) and `whore` (who're). Each is classed as the word it spells: stop when it is in `STOP` (as `were` is),
  otherwise common, and never rare.""",
"""  (won't), `whore` (who're) and `ones` (one's). Each is classed as the word it spells: stop when it is in `STOP` (as
  `were` is), otherwise common, and never rare. So `I'll`, `I'd` and `won't` now count as non-stop tokens in a run
  (as `ill`, `id` and `wont`), where they were stop forms before the folding rule; that is the ruling's intent."""),
# S11 T-scrub contractions (MUST) + generator check
("""apart; every form the rule generates for each clitic base, each `n't` form and each `'ve` form is stop and never
  rare; `ill`, `id`, `hell`, `shell`, `shed`, `well`, `were`, `wed` and `wont` (from `I'll`, `I'd`, `he'll`, `she'll`,
  `she'd`, `we'll`, `we're`, `we'd`, `won't`, and typed plainly) are classed as the words they spell and never rare;
""",
"""apart; every form the rule generates for each clitic base, each `n't` form and each `'ve` form is stop and never
  rare, except the `FOLD_WORDS`, which are classed as below and also never rare; `ill`, `id`, `hell`, `shell`, `shed`,
  `well`, `were`, `wed`, `wont`, `whore` and `ones` (from `I'll`, `I'd`, `he'll`, `she'll`, `she'd`, `we'll`, `we're`,
  `we'd`, `won't`, `who're`, `one's`, and typed plainly) are classed as the words they spell and never rare, so
  `I'll`, `I'd` and `won't` count as non-stop tokens in a run; rule (a) never generates `is`, `ire` or `here` (from
  `i` + `s`, `i` + `re`, `he` + `re`), and every generated form that is a common-list word is in `FOLD_WORDS` or
  `STOP` (the test runs the generator against the common list);
"""),
# S12 T-budget touched: keyless reply
("""    assistant message back, or a reply 4 back, don't tie it;""",
"""    assistant message back, or a reply 4 back, don't tie it; a streamed reply on a call without the mind key that
    holds a run of it neither ties it nor pushes a keyed reply out of the record's last 3;"""),
# S13 T-budget whole-short case
("""a one-sentence
    item is whole-short and always full.
""",
"""a one-sentence
    item is whole-short and always full; so is a helper-built item of two short sentences whose full text is no
    longer than its first-sentence form (`I love him. A lot.`-sized): it carries its full text even when the floor
    alone passes `BUDGET`, and the block is never larger for it than with its first sentence.
"""),
# S14 §5.4 touched record (SHOULD)
("""  that reply; the record keeps his last 3 streamed replies (E). It holds ids only, is never written, logged or sent,
  and changes nothing in the stream.""",
"""  that reply; the record keeps his last 3 streamed replies on calls that carried the mind key (E; `_proxy` hands
  SecretStream its `mind` answer). SecretStream still runs on calls without the key, but their matches are not
  recorded and push no keyed reply out. It holds ids only, is never written, logged or sent, and changes nothing in
  the stream."""),
]

pkg = [
("""| branch `work/secret-SEC1` from `work/secret-s1` (`app/`""",
"""| branch `work/secret-SEC1` (open: the lead approves this name or names an approved branch before SEC1 is sent, decision 3 below) from `work/secret-s1` (`app/`"""),
("""   only the current requests. SEC1's own branch, `work/secret-SEC1` in §2, is not among the three the ruling named.)
""",
"""   only the current requests. SEC1's own branch, `work/secret-SEC1` in §2, is not among the three the ruling named.)
   **Open for the lead before SEC1 is sent:** approve `work/secret-SEC1`, or say which approved branch SEC1 pushes
   to; §2's SETUP step 1 and Branches rule then use that name.
"""),
("""**Lead steps before SEC1.**
1. Check the three start conditions above.
""",
"""**Lead steps before SEC1.**
1. Check the three start conditions above, and settle SEC1's branch (decision 3's open question).
"""),
("""## 2. Builder prompt: SEC1 (paste as is, once §0's three conditions hold)

""",
"""## 2. Builder prompt: SEC1 (paste as is, once §0's three conditions hold)

Before sending, the lead settles SEC1's branch (§0, decision 3). If it is not `work/secret-SEC1`, replace that name in
SETUP step 1 and the Branches rule below.

"""),
("""  is no limit on how many are on file, and nothing on file is dropped from the block (spec §1.1).
""",
"""  is no limit on how many are on file, and nothing on file is dropped from the block for its size or count; the minor
  hold (spec §4) is unchanged (spec §1.1).
"""),
("""SecretStream matched in his last 3 replies, `inject(req_obj""",
"""SecretStream matched in his last 3 replies on calls that carried the mind key, `inject(req_obj"""),
("""| T-store, T-block, T-cost, T-scrub, T-stream,""",
"""| T-store, T-block, T-cost, T-budget, T-scrub, T-stream,"""),
("""   touched record in SecretStream, `inject`""",
"""   touched record in SecretStream (keyed calls only), `inject`"""),
]

owner = [
("""them: the newest one, and any that you or he just brought up, in full, and the rest by how they start.""",
"""them: the newest one, and any that you or he just brought up, in full, as many of the rest in full as fit, and the
  others by how they start."""),
]

p2 = [
("""**Send as its own round after FIX7 is
verified** (lead decision 4, 10 Dec; fix rounds up to FIX7 still move `PageHost.kt`), never folded into a fix round. Places""",
"""**Send as its own round after FIX7 is
verified** (lead decision 4, 10 Dec). Places"""),
]

lead = [
("""SEC1 on `work/secret-SEC1` from `work/secret-s1`
""",
"""SEC1 on `work/secret-SEC1` (name open, decision 3) from `work/secret-s1`
"""),
("""   `*.pre_lead3.md` backups of this round), and run the canary check before every push. The secret itself is never in
   any file.
""",
"""   `*.pre_lead3.md` backups of this round), and run the canary check before every push. The secret itself is never in
   any file. **Open before SEC1 is sent:** SEC1's own branch, `work/secret-SEC1`, is not among the three approved.
   Approve it, or say which approved branch SEC1 pushes to (PKG_SECRET.md §0 and §2).
"""),
]

apply('SECRET_SPEC.md', spec)
apply('PKG_SECRET.md', pkg)
apply('FOR_THE_OWNER.md', owner)
apply('requests/P2_secret.md', p2)
apply('requests/LEAD_secret_order.md', lead)
