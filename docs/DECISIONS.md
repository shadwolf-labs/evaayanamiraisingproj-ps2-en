# Decisions

User decisions of 2026-12-20 are in docs/PLAN.md ("Decisions made by the user"). Decisions taken
while working unattended go here, each with how to reverse it.

## 2026-12-22
1. **Speech layout**: `Rei: "Good morning."` (English speaker label, colon, quotes) instead of 綾波「...」.
   Narration plain. Labels in tools/speakers.json. Reverse: change message_boxes() in tools/scdtext.py (and
   display() in tools/fit.py).
2. **三尉 = "Lieutenant"** (address; "Second Lieutenant" when formal). Was an open question in PLAN.md. Reverse:
   glossary + search/replace in script/en.
3. **Line breaking done by our build**, the game's own breaker disabled for the message window (width 2048);
   long messages split into extra boxes (key press between). Reverse: remove the two patches in tools/elfpatch.py
   and the box splitting in tools/scdtext.py.
4. **Growing files go into DUMMY2.DAT's space** (random filler right after DATA.BIN) - disc size and every other
   file position unchanged. Reverse: use isopatch's shifting instead (tools/build.py).
5. **Translation by helper agents in batches** (script/batches/NNN.tsv -> script/en/NNN.json, checked by
   tools/fit.py), following docs/translation_brief.md; a consistency/review pass comes after.
6. Asuka calls Rei "Wondergirl" (ADV) for ファースト/優等生; Maya calls Ritsuko "Sempai". Reverse: glossary + replace.
7. **Player's thoughts** (Japanese `\1（…）`, narration starting with the name code): `\1: (thought)` - name
   label + parentheses, same as the Japanese shows the name. Reverse: search script/en for `\\1: (`.
8. **Speaker mistakes in the game's own script are kept** (e.g. A00822 is tagged as the player but is Rei's line;
   translated as Rei's words; the label stays as the game has it). To fix one: add an override in tools/scdtext.py
   (noted for review in progress.md).
9. **The game's line breaker is replaced by an English word wrap** (tools/wordwrap.py, real letter widths) - so
   text the program assembles at run time wraps at spaces. Decision 3's 2048-width patch was dropped (the script
   is still pre-wrapped by the build with the same widths, so nothing changes for script text). Tested: captures/t5.
   Reverse: remove the BLOCKS entry in tools/elfpatch.py.
10. **Program text** (items, Rei's word game, talk lines, memory-card messages) is re-laid in its own area with
   every pointer moved (tools/progtext.py). English needs ~15-30% more bytes: the name-entry **kanji window is
   switched off** and its kanji list (7 KB) holds the overflow. English names are typed with the letter board.
   Reverse: remove the 0x1CC668 patch and EXTRA in progtext.py (then the English must fit the original room).
11. Memory-card messages use Sony's official English PS2 wording ("memory card (PS2)", "MEMORY CARD slot 1").
12. **English name entry**: the letter board (記号) types single-byte letters; a letter after a letter becomes
   lower case automatically (I-K-A-R-I gives "Ikari"); Delete removes one whole letter. The limit stays the game's
   (6 double-byte = 12 bytes = 12 English letters; more would overflow the name buffers). Defaults "Nanashi" /
   "Jiro" (名無 次郎 = "No-name Jiro"; kept as romaji like a placeholder name). Reverse: remove the nameentry
   BLOCKS in tools/elfpatch.py.
13. **Message window 90-letter cap raised to 512** (EndTextControl 0x1D1870; the game stopped showing a
   finished box after 90 bytes, plenty for Japanese, too few for English). Proven: captures/t7.
14. **Japanese lettering in pictures** is redrawn in English by tools/picedit.py from script/pictures.json
   (font Bahnschrift, as Oh My Goddess PS2; the old letters are painted over with the surrounding colours).
   Shop logos that are Latin-letter brands are left; katakana logos (Comic Market, Sphere Valley, Matsumoto
   Kiyoshi) are written out in Latin letters in a similar colour. Reverse: AYA_SKIP=pics, or remove an entry
   from pictures.json.
15. **'|' in program text = new row** (item names/descriptions, memory-card text), written as a newline, as
   the Japanese does. Until 2026-12-22 it was sent as a literal '|' (seen in the bookshop, captures/t29).
16. **Movies**: the 61 battle movies (BM*.SFD) have no speech (Whisper large-v3 + anime-whisper agree: roars,
   explosions), so no subtitles. CI.SFD (Broccoli logo) has Dejiko's "Nyo nyo nyo! Broccoli-nyo!" - a sound
   logo, left without a subtitle. EVA_OP.SFD = the song (not subtitled) with one TV-footage timer
   ("残時間 19:12秒") left as it is. SAMPLE.SFD is a middleware demo, unused. Reverse: add subtitles later.
   STAFF.SFD (scrolling Japanese credit roll of the PC/Dreamcast versions) is never played: the scripts only
   call bm* movies (op 67, "MOVIE/SCRIPT/%s.sfd") and the program names only ci.sfd and EVA_OP.sfd - left as
   it is. The PS2 staff roll is the STAFF00-21 pictures (decision 17).
17. **Staff roll pages** (STAFF00-21): names given name first, Hepburn without long-vowel marks, Times New Roman
   (closest to the Mincho of the original); logos and names already in Latin letters kept. Built by
   tools/staffroll.py from script/staff.json; uncertain readings marked (?) in docs/staff.md. Reverse:
   remove the STAFF entries from script/pictures.json.
18. **Stat change message** is put together by the program (name + が + number + 上がりました/下がりました, slots of
   8/16/16 bytes, direction only after the number): English "Fatigue: 2 up" / "Morals: 3 down". Rei's
   mental-care reply format 綾波「%s」 -> Rei: "%s" (as all speech); the player's word 「%s」 -> '%s' (single
   quotes, since it sits inside Rei's double quotes). Reverse: the BLOCKS in tools/elfpatch.py.
19. **Choice windows that would run off the right edge** with the English (23 of them, e.g. "Go to the school
   meeting" at x 420, seen cut off in captures/t74) are moved left just enough by tools/scdtext.py
   fit_choices (right edge kept at x 612). Not moving them would cut the text. Reverse: RIGHT = 9999.
20. **Numbers in text are plain digits** (money \3, numbers \4, stat changes): g_GetValText wrote full-width
   digits (2 bytes each) which look spaced out and wrap badly in English. Patched to 1 byte per digit
   (tools/elfpatch.py: 0x1CA544 and the digit table 0x2158C0). Reverse: remove those two entries.
21. **Quotes inside speech** (2026-12-22): a quoted word inside a spoken line is written with single quotes,
   `Me: "'This one' is a bit much..."` (was `""This one" is..."`, seen captures/t93). Done at build time in
   tools/scdtext.py message_boxes (speech lines only; narration keeps double quotes). Reverse: delete the
   `text.replace('"', "'")` line.
22. **Room for the player's name** (2026-12-22): the line fitter now counts each name code (\1 surname, \2
   given name) as 170 wide, the size of a 12-letter name (the most the keyboard allows), was 90. With a long
   name the game had broken lines a second time ('Aaaaaaaaaaaa: "Okay, I need to / set next / week's
   schedule."', captures/t94). Short names now leave more room at the end of such lines. Reverse: CODE_W in
   tools/textfit.py back to 90.

23. **English title logo** (user, 2026-12-22, option B): the title logo (LOGO.ACS logo.tex and the logo inside TITLE0/1/2.ACS) is redrawn in English by tools/logo.py
in the same style: AYANAMI | RAISING (red box) / NEON GENESIS EVANGELION (original) | PROJECT /
With ASUKA SUPPLEMENTING (navy box) PROJECT. Replaces the earlier rule "keep the logo art". The copyright
line stays Japanese (user). Reverse: remove the "logo" keys from script/pictures.json (and the LOGO.ACS
entry), then build.

