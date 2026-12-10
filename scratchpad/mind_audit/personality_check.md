# Personality check (independent skeptic pass)

Checked against LIVE=/home/user/kyoko-agent/taylor/live (read only). Every line ref below was opened.

## Claim by claim

| id | verdict | correction / note |
|----|---------|-------------------|
| P1 | confirmed | self.js:747-769 assemble() joins the verbatim parts and throws unless they equal the doc (765); mind.js:1143-1146 halts; mind.js:1175 system message. splitDoc self.js:93-99. Records capped at 9,000 (self.js:713, 715-735). serve.py:3855-3936 only gates (identity re-hash 3860-3862, kid, privacy, spend) and adds stream_options. The doc has no `<think>` tag, so the wire rename (wiretag.js:10-11) does not touch it. Not the doc, but trimmed: talk history is the last 24 messages (config.js:25), replies cap at 800 tokens (config.js:14). |
| P2 | overstated | Same file, sha and Mind (runner.mjs:131-139, 187-188). But more than the senses sentence changes: the manifest is probed with closed:true (runner.mjs:176-179), the hands closing line gains the notify clause (self.js:503), and no `look` is passed, so no dress line and no ON YOU block (self.js:497-500); "Your body isn't drawn" (self.js:470). Same self, slightly different RIGHT NOW. |
| P3 | confirmed | self.js:1782-1803 weights, 1811 human = 0.2 + ..., 1825-1829 boredom lift (only on weights > 0) and idle x0.3, 1889-1890 weighted pick. |
| P4 | confirmed | self.js:1685, 1713-1716, 1820-1822. Note: only the latest feel counts, and only its valence; strength is ignored. |
| P5 | confirmed | feel.js:33 values right; self.js:1821 threshold. Also "mean" is -0.2, also not sore. Bitchy does change two small things outside choices: face 'annoyed' and voice speed 1.06 (mind.js:2086, 2094). |
| P6 | confirmed | self.js:1671-1682, 1835-1848, 1852. Searches feed interests (mind.js:2573) and so do titles of pages he reads (mind.js:2612), unless they carry the person's words. |
| P7 | confirmed | self.js:1836-1838; seenTopic +0.1 (self.js:2094-2106); 30-day half-life (self.js:513-517); me: at 0.8 (mind.js:2297) stays >= 0.25 for about 50 days. |
| P8 | overstated | Missing set is right (Taylor_ID.txt:61: conspiracies, fringe history, weird archives, biology, bodies, chemistry; also crate-digging). But several "added" topics are his elsewhere in the file: coins (Taylor_ID.txt:41, 131), gas-station food (:187, :438), nails/jeans (§9 :153). Truly not in the file: red carpet, drag race, GQ, men's underwear, pop singles, eyeliner, archive drops. |
| P9 | confirmed | mind.js:932-936, 807-808, 222. Only with FIT CHECK on; with it off he is told "Never their clothes." (self.js:277). |
| P10 | confirmed | life.js:202, 115, 295, 328; mind.js:1887; self.js:1787-1788. Also -8 every time he is spoken to (life.js:331-335). |
| P11 | confirmed | life.js:195, 326, 296-298, 319-324; mind.js:2090-2091; self.js:1789. Small add: flirt itch is also off when his stance to them is cool/avoid/cut (sf0 >= 1, self.js:1774, 1789) and it drops 10 when they flirt back (life.js:303). |
| P12 | confirmed | self.js:1791-1794, 1863-1867. Miss: the text itch is not scaled by his stance (see Missed 1). |
| P13 | overstated | "Only marks backed by real words" is wrong for stances: avoid, cut off, let back in and over it are backed:false (people.js:37-38) and pass without any check (people.js:589-590). Only warmer/cooler/trust/distrust/interested/bored/irritated/receipt need backing. Also liking, trust, interest and irritation never steer any itch; only stance does (people.js:141-145; self.js:1774, 1814-1815). They are words in RECORDS (people.js:108-123). |
| P14 | confirmed | life.js:78-81; self.js:441-447; self.js:1741. Also idle weighs +0.8 under energy 45 and +0.4 early/morning (self.js:1803). |
| P15 | confirmed | Taylor_ID.txt:170-171; mind.js:225, 1055; self.js:320-326, 342; mind.js:164-168. Add: HOUSE RULES always says "haggling is fine, overriding isn't" (self.js:397), and with someone cut off the code bracket says "a flat no or three words is an answer" even with Free will off (people.js:150-155, mind.js:777). |
| P16 | wrong | The retry fires only on a reply with nothing at all: no kept think, feel, look, do or say AND no wait (mind.js:1263-1267; think pushed as a part at 1449). A reply of think + wait with no say stands even with Free will off. "Say at least one thing back" is prompt only (self.js:316). |
| P17 | confirmed | self.js:387, used only when willOffAt is set (self.js:396, 405-406). |
| P18 | confirmed | self.js:1294-1302, 1318-1319; mind.js:167; Taylor_ID.txt:126. Also any say that ends in ";" or holds a brace or "=>" is dropped whole as code (self.js:1294). |
| P19 | confirmed | mind.js:2385-2389 (also blocked with the wall up), 223; config.js:49; self.js:1688. |
| P20 | confirmed | self.js:998, 1000, 1326-1347, 933-982 (BANNED_81 matches §5-A Taylor_ID.txt:81); mind.js:1785-1797, 1798-1808. Regen adds a bracket fact, never words in his mouth. |
| P21 | overstated | In practice never: the wall is retired (config.js:81, mind.js:2102) and the snap turn is retired too (body.js:75-76 snap:false; nothing sets it true), so mind.js:1736 never strips a pet name. |
| P22 | overstated | Ledger WHY, archive READ, bookmark why, human-step backing, manual: right (self.js:343-352, 647-648; mind.js:2361-2378). Stances are not all backed (see P13). Bookmark why is optional. |
| P23 | confirmed | self.js:2077-2092; only like/interest read by _topic (1836) and seenTopic (2099); hate/want/habit only in tastesLine (self.js:519-531). A hate never steers browsing away. |
| P24 | confirmed | feel.js:78-89; mind.js:2092; self.js:331. Carried in the handoff (mind.js:2762) but nothing reads it. |
| P25 | understated | Core holds: brackets say "You want X" (self.js:1852-1878). Corrections: feelings() has no caller anywhere, not even the builder view (main.js:1785 uses activityText only); rtReach also promises "what you're up to", and bracketHead gives only the clock (self.js:367-368, 796-810; life.js:282-286). With Free will on he also gets up to two other pulls named (self.js:1902-1907), still with no reason. |
| P26 | overstated | Prompt-only is right. The evidence is stale and mis-cited: the "0 of 16" and fringe/wing finding is VOICE_VERDICT.md:15, 162-163, 232-257 (not 177-180), measured on the doc before the fix. FIXES.md:16-34 rewrote §5-A VAIN, §9 and §8/§14 for the current 52,742-byte doc; the 5-sample recheck (FIXES.md:125-140) saw register "only lightly", no regional word, and the mirror still went to the fringe. |
| P27 | confirmed | self.js:272; mind.js:195-196, 745-750, 1178-1186; serve.py:3877-3893; self.js:393-426; mind.js:2208-2224. femboy/boy are deliberately not minor markers (kidguard_words.js:5). |

## Missed

1. Closed-app texts ignore his stance: text weight (self.js:1791-1794) is never multiplied by stanceFactor (only reach, comment, fish at self.js:1815; flirt gated at 1789). Someone he cut off or is avoiding can still get his closed texts.
2. How he feels about a person (liking, trust, interest, irritation) changes no code choice; only stance does (people.js:141-145, self.js:1814-1815). Irritation fading is words in RECORDS only.
3. Mood strength is ignored; one feel word's valence over 2 hours is the whole mood input (self.js:1713-1716, 1820-1822).
4. life.js feelings() is dead code (life.js:269-277, no caller).
5. Haggling has an always-on prompt line (self.js:397) and a cut-off person gets a code bracket allowing a flat no with Free will off (people.js:153).
6. Clothes-first toward them is gated by honesty: FIT CHECK off says "Never their clothes" (self.js:277) and a say about their clothes with no glance or words behind it is cut (mind.js:171 CLAIM_LINE.CLOTHES). Intended, but it limits a core trait.
7. Hates never steer browsing away from a topic (self.js:1835-1838, 2099).
8. Page titles he reads also become interests (mind.js:2612).
9. His own moments are capped: 4 an hour, 2 alone, 40 a day (config.js:33), x3 with Free will (config.js:45, 52-58).
10. Code ban also drops speech ending in ";" or with a brace (self.js:1294).
11. Talk history is only 24 messages and replies cap at 800 tokens (config.js:14, 25), which limits long garment reads he is supposed to give (Taylor_ID.txt:141).

## Corrected answer

Partly, and the reader's picture is mostly right, with a few corrections.

His whole identity file goes to the brain word for word on every turn. He halts rather than run on a broken file. The closed-app runner uses the same file. Its RIGHT NOW block differs a little more than the reader said: the manifest is the closed one, and he has no body or outfit lines.

The code does carry real parts of him, but only for what he does on his own time:
- the vanity hunger (compliments feed it, being ignored makes it worse);
- night-time lust, a 6-hour stop after a no;
- boredom that starts things;
- the night-owl energy curve;
- a glance at their clothes when FIT CHECK is on;
- his own browse topics;
- the standing want to be human;
- a 2-hour push from his last feel word.

Gaps the reader got right:
- He is never told why he wants a thing.
- Likes, hates and wants are kept with no reason.
- The "about:" part of a feel tag goes unused.
- Bitchy, catty and petty count as good moods.
- One recorded taste takes over the browse suggestion.
- The code ban is stricter than his file.

Corrections:
- Free will off does not force him to speak. Only a fully empty reply is retried; a thought plus a wait with no words stands. The "say something back" is a prompt line.
- Not every relationship move needs backing: avoid, cut off, let back in and over it go through with no check.
- How much he likes or is irritated with someone steers nothing in code. Only his stance does, and his closed-app texts ignore even that.
- Pet names are never stripped now. The wall and the snap are both retired.
- feelings() has no caller at all.
- The "0 of 16 East Texas" result was on the doc before its voice fix. The 5-sample recheck after the fix showed the register only lightly.

His voice, his slang, his cattiness, his flirting words and his refusals are still the prompt alone.
