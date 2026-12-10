import re, os, sys
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'hands')
F = {k: re.sub(r'\s+', ' ', open(os.path.join(H, k), encoding='utf-8').read()) for k in ('PHASE1_DESIGN.md', 'PHASE2_OUTLINE.md', 'FOR_THE_USER.md')}
def cnt(s): return {k[:6]: v.count(s) for k, v in F.items() if v.count(s)}
GONE = [
 ('1', "| `js/kidguard.js` | Word tables"), ('1', 'blocked_hosts'), ('1', 'lifted only by the paired owner'),
 ('1', 'lifting a KidGuard block'), ('1', 'a minor in a sexual context. That site'), ("1", "owner's lift"),
 ('1', 'lift needs the pairing'), ('1', 'category and the host'), ('1', 'category and host'), ('1', 'category count'),
 ('1', 'counts by category only'), ('1', 'the server word tables'), ('1', 'second flag on'),
 ('2', 'doc-patch list'), ('2', 'doc patch rewords'), ('2', 'Safety switch build rewords'), ('2', 'with the identity-file patch, so no line'),
 ('3', 'only once the owner has typed a monthly cap'), ('3', 'the owner types in that confirm'),
 ('3', 'Master off turns them all off after one confirm.'),
 ('4', 'turns every hands switch off and clears'), ('4', 'papers restore turns them off and clears'),
 ('5P2', "the owner's card shows nothing the ages pass hasn't cleared** (pixelated"),
 ('5', 'Your view of his screen stays blurred till checked, whatever you set.'),
 ('7', 'unconditionally'), ('8', "(never under the owner's minimum)"), ('8', 'nothing is refused for contrast.'),
 ('9', 'stops that kind of act for 24 hours on that account. - A suspension'),
 ('10', 'unless the owner started it. '),
 ('11', '[They shut your account at SITE.]'),
 ('12', 'He never likes, follows or messages'), ('12', 'never changes them'),
 ('13', 'Your switches and Stop always work'),
 ('14', 'Everything else protective: your Safety switch'),
 ('15', 'ages-pass calls an hour** | 400 | 400'),
 ('15', 'the phone-setting ticks, the screen caps | The'),
 ('16', 'phone: what for'), ('16', 'if you\'ve got a reason, or <do>open'),
 ('17', '(`termux-open-url`), downloads.'),
 ('2', 'This is the only identity-file edit in the hands'), ('2', 'The only identity-file edit anywhere'),
]
PRESENT = [
 ('1', 'data/kid_blocked.json'), ('1', 'data/kidguard_words.json'), ('1', "life.rest(30,'kid')"),
 ('1', '[That crossed the one line that never moves. You left it there and stepped away.]'),
 ('1', "[The house closed that page and your screen. That site's blocked for you.]"),
 ('1', 'Built once, by the safety-switch build; the hands extend it'), ('1', 'no lift'),
 ('2', 'ships with the payment path'), ('2', 'The money line is unchanged in this build'),
 ('2', "when the Money lock's switch arrives in Phase 2, his money line gets reworded so it stays true with a cap"),
 ('3', 'Master OFF never turns the Money lock off; only its own toggle does, with a monthly cap typed in its confirm (`safety/DESIGN.md` §2.1, §3.2)'),
 ('3', 'Master OFF never turns the **Money lock** off; only its own toggle does, with a monthly cap typed in its confirm (`safety/DESIGN.md` §2.1, §3.2)'),
 ('3', 'except the Money lock, which only its own switch with your cap turns off.'),
 ('4', 'forces the master and every hands Safety item back ON'), ('4', "Where the hands' 11 keys join the safety-switch build"),
 ('4', 'safety_off_items'), ('4', 'SAFETY_NAMES'), ('4', "`runtimeBlock`'s cache key"), ('4', '"safety partly off"'),
 ('5', 'The FIXED 1 cover'), ('5', 'accessibility overlay'), ('5', "the owner's view of his screen shows nothing the ages pass hasn't cleared**, wherever it is"),
 ('6', 'except while you take the wheel yourself (for a check), when you see the page as it is'),
 ('7', "stay dropped while the Honesty gates item is on (his file's integrity clause still says it)"),
 ('8', "not under the owner's minimum while the Readable captions item is on"), ('8', "his captions never under the owner's minimum size"),
 ('9', "Mechanics (the site's own wall, which the house mirrors; not part of Account caps)"),
 ('10', "FIXED 2: the owner's control of their own phone"), ('10', 'lend mode never starts within 60 seconds'),
 ('11', '[SITE shut your account.]'),
 ('12', 'The app lets no like, follow or message of his go to anything or anyone flagged or not yet checked (with Eyes off or words only, anything with pictures counts as not checked)'),
 ('12', 'the app lets him look through Settings and your home screen but not change them'),
 ('13', 'Your switches, Pause and Stop always work, at once.'),
 ('14', 'Everything else protective is on your Safety switch, or is one of your own settings (sites, open web, his sight).'),
 ('15', "400 while the Hourly cost breaker is on; none with it off"), ('15', 'values held by the Hourly cost breaker item'),
 ('16', 'Pick it up with <do>phone</do> (anything after a colon is yours to add or not)'), ('16', '`phone: WORDS`'),
 ('17', 'Termux:API downloads (`termux-download`)'), ('17', 'R1\'s "no downloads" (now Safer browsing)'),
]
print('GONE (must be 0):')
for n, s in GONE:
    c = cnt(s); print(f'  [{n}] {s!r}: {c or 0}')
print('PRESENT:')
for n, s in PRESENT:
    c = cnt(s); print(f'  [{n}] {s[:90]!r}: {c or "MISSING"}')
