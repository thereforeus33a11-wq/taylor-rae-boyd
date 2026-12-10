# Credits

## Chosen sources (shortlist of 5 Dec 2026)
All chosen sources are public domain or CC0, so no attribution is legally required. These courtesy lines can go in the app's About page. No source name is ever to be linked to Taylor in marketing.

Primary sources:
- lv_hester: LibriVox recordings read by "Allyson Hester" (https://librivox.org/reader/1901), public domain. Clips from: My Doggie and I, ch. 1 (R. M. Ballantyne), https://librivox.org/my-doggie-and-i-by-robert-michael-ballantyne/ ; A Comic History of the United States, sec. 1 (Bill Nye), https://librivox.org/comic-history-of-the-united-states-by-bill-nye/ ; The Angel of Terror, sec. 2 = ch. 3 (Edgar Wallace), https://librivox.org/the-angel-of-terror-by-edgar-wallace-2/
- globe:S_002191: Speech from the GLOBE corpus (Wenbin Wang, Yang Song, Sanjay Jha; https://huggingface.co/datasets/MushanW/GLOBE_V3 and https://huggingface.co/datasets/MushanW/GLOBE_V2), derived from Mozilla Common Voice English, CC0-1.0. Speaker id S_002191 (same recordings as S_008023). Speakers are anonymous; no attempt is made to identify them.

Blend partners:
- globe:S_007685: Speech from the GLOBE corpus (as above), CC0-1.0. Speaker id S_007685 (same recordings as S_020205).
- lv_castille: LibriVox recordings read by "Pam Castille" (https://librivox.org/reader/8664), public domain. Clips from: The Girls of St. Wode's, sec. 8 (L. T. Meade), https://librivox.org/the-girls-of-st-wodes-by-l-t-meade/ ; Celebration of Dialects and Accents, Vol. 2, sec. 14 (Aesop), https://librivox.org/celebration-of-dialects-and-accents-vol-2-by-aesop/
- lv_hendren (conditional, see SHORTLIST.md): LibriVox recording read by "Annie Hendren" (https://librivox.org/reader/18759), public domain. Clips from: Black-Eyed Susan, sec. 5-6 (Ethel Calvert Phillips), https://librivox.org/black-eyed-susan-by-ethel-calvert-phillips/

Reserve (not used yet; needs its own short vet first):
- ltr_7910: raw LibriVox chapters read by "southernemma" (https://librivox.org/reader/7910), public domain. If the LibriTTS-R copies are ever used instead, the CC BY 4.0 line under "LibriTTS-R" below is required.

## Sources inside the build variants (voice7/build, 5 Dec 2026)
All are public domain or CC0, so these lines are courtesy only. Every take is a new performance by a teacher model, cloned from a changed reference; no source audio is in any take.
- hmod2: lv_hester ("Allyson Hester", LibriVox, public domain), timbre changed.
- gmod2: globe:S_002191 (GLOBE / Common Voice, CC0-1.0), timbre changed.
- ghblend: globe:S_002191 50 % + lv_hester 50 % (blend).
- ghcblend: globe:S_002191 40 % + lv_hester 35 % + lv_castille ("Pam Castille", LibriVox, public domain) 25 % (blend).
- mixmod: globe:S_002191 40 % + globe:S_007685 (GLOBE / Common Voice, CC0-1.0) 30 % + lv_hester 30 % (blend), then timbre changed.
- lv_hendren is not inside any variant (comparison speaker only).
- Teachers: Chatterbox 0.5B (MIT; Perth watermark kept), VoxCPM2 (Apache-2.0), Ming-3.0-tts-0.5B (MIT).

## Full candidate list from the sweeps (chosen ones are repeated above)
Candidates that were not chosen need no credit unless a later step decides to use them. Then the CC BY lines are required.


## LibriVox (public domain), all screened readers
No attribution is required for public-domain LibriVox recordings. Courtesy credits:
- lv_hendren: LibriVox recording read by "Annie Hendren" (https://librivox.org/reader/18759), public domain. Source: https://librivox.org/black-eyed-susan-by-ethel-calvert-phillips/
- lv_hester: LibriVox recording read by "Allyson Hester" (https://librivox.org/reader/1901), public domain. Source: https://librivox.org/the-angel-of-terror-by-edgar-wallace-2/
- lv_castille: LibriVox recording read by "Pam Castille" (https://librivox.org/reader/8664), public domain. Source: https://librivox.org/the-girls-of-st-wodes-by-l-t-meade/
- lv_arwine: LibriVox recording read by "Catherine Arwine" (https://librivox.org/reader/20131), public domain. Source: https://librivox.org/sunbridge-girls-at-six-star-ranch-by-eleanor-h-porter/
- lv_savannah: LibriVox recording read by "Savannah" (https://librivox.org/reader/7708), public domain. Source: https://librivox.org/historic-girlhoods-volume-1-by-rupert-s-holland/
- lv_stehlik: LibriVox recording read by "kandice stehlik" (https://librivox.org/reader/7584), public domain. Source: https://librivox.org/the-turn-of-the-tide-by-eleanor-h-porter/
- lv_holtz: LibriVox recording read by "Sarah Holtz" (https://librivox.org/reader/6171), public domain. Source: https://librivox.org/the-iron-horse-by-r-m-ballantyne/
- lv_jarmard: LibriVox recording read by "Emily Jarmard" (https://librivox.org/reader/3083), public domain. Source: https://librivox.org/the-shepherd-of-the-hills-by-harold-bell-wright/

## GLOBE_V2 (CC0-1.0, no attribution required)
- Speech from the GLOBE_V2 corpus (Wenbin Wang, Yang Song, Sanjay Jha, https://huggingface.co/datasets/MushanW/GLOBE_V2), a cleaned subset of Mozilla Common Voice 14 English, dedicated to the public domain under CC0-1.0. Speaker ids used: S_002191, S_007685.

## LibriTTS-R (CC BY 4.0, attribution required)
- Speech from LibriTTS-R (Yuma Koizumi et al., 2023, https://www.openslr.org/141/ ; mirror https://huggingface.co/datasets/mythicinfinity/libritts_r), licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Derived from LibriTTS (Heiga Zen et al., 2019) and LibriSpeech, which use public-domain LibriVox recordings. Changes: utterances selected, joined and resampled to 16 kHz mono. Speakers used: 1901 (LibriVox reader "Allyson Hester"), 7910 (LibriVox reader "southernemma").
- If MLS English segments are used for these speakers: Multilingual LibriSpeech (Vineel Pratap et al., 2020, https://www.openslr.org/94/ ; mirror https://huggingface.co/datasets/parler-tts/mls_eng), CC BY 4.0.
- If HiFiTTS-2 segmentation is used: HiFiTTS-2 (NVIDIA, 2025, https://huggingface.co/datasets/nvidia/hifitts-2), CC BY 4.0.

## CREMA-D (ODbL 1.0 + DbCL 1.0; notice required; share-alike on derivative databases)
- Contains information from CREMA-D (Houwei Cao, David G. Cooper, Michael K. Keutmann, Ruben C. Gur, Ani Nenkova, Ragini Verma, 2014, https://github.com/CheyneyComputerScience/CREMA-D), which is made available under the ODC Open Database License (ODbL) v1.0 (https://opendatacommons.org/licenses/odbl/1-0/); individual contents under the Database Contents License (DbCL) v1.0. Actor used: 1007. Status: rejected (ODbL share-alike is not allowed under rule 1).

## Podcasts and voice actors (find_acting; CC BY / CC0)
Status: not chosen (named private guests without a documented release; music and content issues; see SOURCES.json). Changes for all: short excerpts cut, joined, silence-trimmed and resampled to 16 kHz mono.
- Everyday Superhumans podcast (hosts Kyle and Caroline), episodes "Ashley Fontenot" (https://archive.org/details/AshleyFontenot), "Running for Cade" (https://archive.org/details/RunningforCade), "Rollin With Alpha Bitch and the Cajun Roller Girls" (https://archive.org/details/RollinWithAlpha) and "11 21 15 Joel Ohmer Mono" (https://archive.org/details/112115JoelOhmerMono). Licence on archive.org: CC BY 3.0 (http://creativecommons.org/licenses/by/3.0/); the show notes say CC BY 4.0 and ask for "a name drop". Credit: "Everyday Superhumans". Used for ids ia_es_ashleyf, ia_es_maegan, ia_es_denise, ia_es_caroline_joel.
- "Episode 4 - Quickie Flash Cast" by Naiomi Pitre (https://archive.org/details/NaiomiPitreEpisode4-QuickieFlashCast), CC BY 2.5 (http://creativecommons.org/licenses/by/2.5/). Used for id ia_naiomi.
- Voice clips by AmeAngelofSin on Freesound (https://freesound.org/people/AmeAngelofSin/), CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). She asks for credit plus a link to the sample or her profile. Clips: "You're so lazy - sarcasm" (https://freesound.org/people/AmeAngelofSin/sounds/393615/), "Are you crazy? - questioning" (https://freesound.org/people/AmeAngelofSin/sounds/393614/), "Anything you want, just no heights. - sarcasm" (https://freesound.org/people/AmeAngelofSin/sounds/393588/), "Ok, Not too fast, i have little legs - happy" (https://freesound.org/people/AmeAngelofSin/sounds/393604/), "I would punch a bee before i would do that - angry/disgusted" (https://freesound.org/people/AmeAngelofSin/sounds/393608/), "Fine. If you need me, I'll be at my house - angry" (https://freesound.org/people/AmeAngelofSin/sounds/393585/), "aww, i was hoping to stab something - dissappointed" (https://freesound.org/people/AmeAngelofSin/sounds/393613/), "Yall don't want no static" (https://freesound.org/people/AmeAngelofSin/sounds/345050/), "Nice to see you around - Happy" (https://freesound.org/people/AmeAngelofSin/sounds/393606/), "I can't believe i made it" (https://freesound.org/people/AmeAngelofSin/sounds/345046/), "hello, goodbye, traveling talk" (https://freesound.org/people/AmeAngelofSin/sounds/362667/), "Good morning" (https://freesound.org/people/AmeAngelofSin/sounds/339267/), "Female hero rpg request" (https://freesound.org/people/AmeAngelofSin/sounds/345048/). Used for id fs_ame.
- Voice clips by shadoWisp on Freesound (https://freesound.org/people/shadoWisp/), CC BY 3.0 (https://creativecommons.org/licenses/by/3.0/). Clips: "RPG female protagonist lines" (https://freesound.org/people/shadoWisp/sounds/249787/), "succubus lines.wav" (https://freesound.org/people/shadoWisp/sounds/257478/). Used for id fs_shadowisp.
- Voice clips by pyro13djt on Freesound (https://freesound.org/people/pyro13djt/), CC0 1.0, no attribution required (courtesy credit). Clips: "Mudkip2016.wav" (https://freesound.org/people/pyro13djt/sounds/337998/), "What Are You Doing.wav" (https://freesound.org/people/pyro13djt/sounds/331911/). Used for id fs_pyro.
