# Progress

## 2026-12-22 (night) - choices fixed, first battle played in English
- Finished:
  - Choice windows (Yes/No, lunch box, all 0x3D menus) work again (fix above, proven captures/t43-t45; the
    cursor shows after the first Up/Down press, Cross = No/cancel - original behaviour).
  - Stat change message is built by the program from pieces: now "Fatigue: 2 up" / "Morals: 3 down" (was
    "Fatigueが２上がりました"), and Rei's mental-care reply format 綾波「%s」 -> Rei: "%s" (decision 18).
    Proven: fresh boot shows "Intellect: 2 down / Cooperation: 3 down ..." (captures/t61). Mental Care word
    game: the player's word was in 「」/“” marks - now single quotes: 'Aa'...what is that? / Rei: "'Aa' is a
    man, Lieutenant A's dangerous friend. Relation: Family." (captures/t73; tested by writing the new bytes
    into the running game, same bytes as on the disc).
  - Played from 9 April to the first battle (5 May, Sachiel) and through it (captures/t57-t60): all
    dialogue, the battle screens, "UNIT 01" plate and the Angel card "THE THIRD ANGEL / SACHIEL / ATTACKS" are
    English in game. Nothing broken seen.
  - tools/autoplay.py: plays weeks by itself (recognises status screen, menu, schedule grid, Yes/No, stuck
    choice windows), saves at each Sunday. Used for long test runs.
  - STAFF00-21.TEX copied into work/data: the build no longer needs work/pics/raw (750 MB on C:, deletable).
- Learned: save states are filed under a checksum of the program file; after a program change copy the
  .p2s to the new checksum name (see captures/pcsx2/sstates) - its memory still has the old program.
  First battle date comes from g_AyanamiEventGenerateTbl (event 1 around 1-7 May). Schedule weeks are
  pre-filled with School once term starts.
- Save states: checksum 64ED1761 22/24 = Sunday 30 April (week before the battle), 26 = after the battle
  (7 May), 19 = 9 April, 27/28 = fresh boot of that build (2 / 9 April). Current disc checksum 17C86844.
- Long self-play (captures/t74, 7 May - 14 July): 4th, 5th and 6th Angel battles, Asuka's arrival, exams,
  Tanabata - all English. Found and fixed: choice windows cut off at the right edge (decision 19; the moved
  windows are worked out from measured sizes, not yet seen in game).
- Second long self-play (captures/t76, 15 July - 27 Sept): 7th, 8th, 9th Angel battles, hot spring trip - all
  English. Fixed: numbers in text (money "\3", stat changes) were full-width digits that broke the line
  ("You now have １２００００ / yen."); the program now writes plain digits (decision 20, seen in game
  captures/t78). Word wrap no longer ends a box after "Mt." (it had split "Mt. / Asama").
- Third self-play (captures/t79, 24 Sept - 3 Nov): 9th and 10th Angel, sports day, school play - all English.
  (autoplay misread a red CG as the schedule screen and stalled at the school play; fixed in autoplay.py.)
- Fourth self-play (captures/t80, 4 Nov - 6 Jan): 11th (MAGI hacking) and 12th Angel, exams, Christmas, New
  Year - all English. A report-card choice was still cut off there, but only because save states keep the
  whole script in memory from boot (checked: memory has x 455, the new build 355). From state 42 on, the
  moved positions are written into the state's memory too.
- Fifth self-play (captures/t82, 6 Jan - 10 Mar): 13th, 14th, 15th Angel battles - all English, nothing broken.
- Sixth self-play (captures/t83, 10 Mar - ending): 16th Angel, the end-of-year memories walk, Dummy Plug
  reveal, Kaworu/17th Angel, the ending, the English staff roll, the epilogue and "Save the system data"
  - a whole year played start to end in English. After that the game returns to the title (attract loop).
- Asuka route (fresh boot of the current disc, title -> ASUKA -> NEW GAME; state 50 = 10 June): opening with
  Ritsuko, Misato, the fleet and Asuka's arrival on the carrier - all English (captures/t89). Long run t90.
- Asuka run t90 (10-25 June): Gaghiel battle at sea in English; autoplay then stalled on the name keyboard.
  autoplay.py now recognises the keyboard (tools/kbd_patch.npy, the Hira/Kata/Kanji column) and types one
  letter then OK (Up, Right x11, Circle). Name entry asks surname, then given name ("Please enter your
  given name.") - English. Fixed: nested double quotes in speech (decision 21).
- Asuka run t94 (25 June - 12 Sept): 7th Angel (Israfel) battle, exams, swim meet, summer festival,
  fireworks, NERV pool, stat messages "Knowledge: 3 up" - all English, choice windows fine. Found: with a
  12-letter player name the game broke the player's lines twice - fixed (decision 22), proven on a fresh boot
  with a 12-letter name (captures/t96: 'Aaaaaaaaaaaa: "Okay, I need to set / next week's schedule."').
  autoplay: AYA_NAMELEN=N types N letters at the name keyboard. States: 57 = fresh Asuka 10 June, 59 = 3 July
  (both current disc), 56 = 12 Sept (older script in memory).
- Asuka run t97 (12 Sept - 26 Oct): 9th Angel (blackout), sports festival, Kaji/Ritsuko evening, 10th Angel
  (Sahaquiel), ramen - all English. (Its double line breaks come from the older script in state 56; fixed.)
- Asuka run t98 (26 Oct - 1 Jan): 11th Angel (MAGI), 12th Angel (Leliel), exams, report-card choice (fits),
  Christmas, New Year's Eve - all English.
- Asuka run t99 (1 Jan - ~22 Feb): 13th Angel (Unit-03), 14th Angel, Kaji's last scenes, 15th Angel (Arael)
  - all English.
- Asuka run t101 (from state 64, ~18 Feb - ending): 15th Angel (Lance), 16th Angel, Asuka's disappearance and
  return, Kaworu / 17th Angel, the Eva Series battle, her ending, English staff roll with cast list, epilogue,
  "Save the system data" - the Asuka year played start to end in English. (Nested quotes still seen there
  came from the older script in that state; fixed by decision 21.) The run was stopped near its end by
  Claude Code because the PC was low on memory - our PCSX2 had already closed.
- Learned: the --end state of a run can be saved mid-movie (t99 -> state 65); loading such a state gives a
  black screen in PCSX2 (t100). Continue from the last Sunday save (--save slot) instead.
- Seen in the opening movie: the anime's own burned-in 残時間 18:07秒 ("time remaining") counter - footage
  lettering, not speech or credits; left as is like other artwork lettering.
- For the user (optional, part B of docs/pictures.md): battle map B_MP13 shows 作戦行動予定図 with the game's
  own "OPERATING SCHEMATIC" under it - left as is, like other artwork lettering, unless you want it redone.
- User (2026-12-22): repo = github.com/shadwolf-labs/evaayanamiraisingproj-ps2-en (CLAUDE.md, PLAN.md).
- Staff readings checked (docs/staff.md end): Kumi Sakuma (was Kurumi), Ikuo Kuwana (was Ikuro); 5 more
  now sourced; 17 have no reading online and keep the common reading. Rebuilt; pages 03/05 checked.
- Asked the user: Yosshaman (recommend keep), copyright line (recommend leave), artwork lettering
  (recommend leave).
- User decisions 2026-12-22: Yosshaman kept, copyright line left, artwork lettering left (PLAN.md).
- tools/review.py (from Oh My Goddess): plays test_j.iso in our PCSX2 copy in a normal window with sound
  and controller; `review.py SLOT` starts from a save state. Started for the user's first review.
- User review 1: title screen mostly Japanese -> chose option B: English logo (decision 23, tools/logo.py,
  picedit "logo" key). Built; all three title variants checked in previews. User approved it in game.
- Clean-up (user, 2026-12-22): deleted old test screenshots (captures/tNN, boot1), save states of older
  disc versions (other CRCs), .backup states, state 65 (mid-movie, black), picture previews/sheets,
  __pycache__, scratchpad; ~3.3 GB freed. Kept: both ISOs, work/ (needed to build), out/, current states.
- Review window closed by itself twice (log: clean shutdown, no error, no hotkey); cause not found.
- v1.0 RELEASED (user, 2026-12-22): github.com/shadwolf-labs/evaayanamiraisingproj-ps2-en, release v1.0 =
  Evangelion.Ayanami.Raising.Project.English.v1.0.xdelta (10.1 MB) + README.txt. tools/release.py and
  vcdiff.py (from Oh My Goddess) make the patch and check it; the real Delta Patcher
  (tools/deltapatcher_test.ps1) reproduces test_j.iso exactly (MD5 5decd3f61ade22117ad89aea19208828); the
  uploaded patch was downloaded back and matches. Personal folder paths replaced by relative ones before the
  first commit. Clean-up after release: save states, test screenshots, work/build, work/movies removed;
  work/pics/raw now holds only the 62 picture files the build needs; rebuild gives the same disc.
- Next: user's real-PS2 check and further review; fixes go into a v1.1.
- (older) both routes played through. Remaining: the user's review (REVIEW_LOG.md, two scenes per viewing),
  the open decisions below, optional (?) staff readings, then real-PS2 check and release prep.

## 2026-12-22 (evening) - interface pictures in English
- Finished:
  - tools/picedit.py draws English lettering into the game's pictures from script/pictures.json (decision 14).
    Done: status screen (13 stats, Spirit/Mind/Body), date box (04/02 SUN), schedule help and weekday badges,
    name keyboard (Hira/Kata/Kanji/ABC, Del/OK/End), options (Output, Sound FX, Voices, Lo/Mid/Hi), "Money"
    (goods + 8 shops), shop stat labels, save slots (Rei/Asuka, month/day), town map (Park, COMIC MARKET,
    Sphere Valley, Matsumoto Kiyoshi), battle plates (UNIT 00/01/02), the 16 Angel title cards
    ("THE THIRD ANGEL / SACHIEL / ATTACKS"), and "Translation by shadwolf-labs" on the title screen.
  - Seen in game (fresh boot, captures/t26-t29): keyboard, date box, status screen, town map, goods "Money",
    load screen. Still to see in game: schedule help, options, shops' stat labels, battle plates, Angel cards,
    title credit.
  - Fixed: '|' in item names/descriptions was printed as a character instead of starting a new row (bookshop,
    captures/t29); now written as a real new row (decision 15).
- Learned: pictures are loaded at boot, so a save state never shows picture or program changes - always a fresh
  boot (about 7 minutes to the main screen). The main menu opens with Cross.
- Files the pictures come from are now copied into work/data, so work/pics/raw (750 MB on C:) is not needed by
  the build any more and can be deleted (ask first is not needed: it is our own extracted copy).
- Staff roll (22 pages) drawn in English (decision 17): tools/staffroll.py + script/staff.json, transcription
  and readings in docs/staff.md. Uncertain name readings are marked (?) there - worth a check before release.
- Movies surveyed (tools/movies.py, decision 16): no subtitles needed. Battle movies have no speech (two
  Whisper models agree); STAFF.SFD and SAMPLE.SFD are never played.
- Review fixes: S01027 "pallet guns" (glossary), S00343 Asuka's "ええっ" = "Huh?!" (was "Yes").
- Other windows that break lines (dialogs, save slots) already use our word wrap (NOTES).
- Seen in game (fresh boot, captures/t32-t33): title credit (no overlap with the menu), item text in rows,
  shop stat label "Intellect +10".
- **Bug found and fixed**: no choice window could open (stuck at "Does this look all right?" after setting
  the schedule) - the program-text packer had reused the bytes of "selwin", the choice window's picture name,
  which the code reads directly. Now such strings stay put (NOTES). Proven in game (captures/t43).
- Didn't work (because of that bug): jumping the title script into the game's debug menu (to reach battle test / staff roll quickly)
  gives only a black screen (captures/t34-t38), at main's start and after the opening alike. Removed again.
- Next: Angel cards, battle plates and staff roll still only checked in previews - they appear in the first
  battle (week ~2-3?) and at an ending; a save near the first battle would let a run reach them.

## 2026-12-22 (later) - whole script in English, in game; English name entry works
- Finished:
  - All text translated: script batches 001-050 (11,437 lines) and program text P1-P3 (items, word game,
    talk, memory card; 1,152 strings incl. sentence pieces). Checkers: fit.py and progfit.py 0 errors.
  - Fixed: long English boxes were cut after 90 letters (game limit in EndTextControl; raised to 512) -
    proven in captures/t7.
  - English name entry (decision 12): keyboard opens on the letter board, single-byte letters, automatic lower
    case, Delete removes one letter, 12 letters max. Proven: typed "Ikari" / "Tom" -> "My name is Tom Ikari.",
    "Rei: \"Tom... Ikari...\"" (captures/t18, t19). Default name Nanashi / Jiro.
  - Played the opening into the first week (captures/t20): all English up to the main screen.
  - Multi-box messages now split at a sentence end, or evenly (no more 3 rows + 1 lonely row).
  - Pictures decoded by a helper: tools/pics.py, docs/pictures.md - 64 pictures with interface text.
- Learned: inputs pressed while the keyboard opens are lost (tests wait 3-4 s after opening). The two-cell
  buttons (Delete / Confirm) are one cursor step each. Save states 5 (before name entry), 6 (after), 7 (first
  status screen) are in captures/pcsx2/sstates.
- Not yet English: pictures (status screen stat names, date "04月02日 日曜日", schedule, shops, options, keyboard
  tabs/buttons, Angel title cards, staff roll), title credit, movies.
- Note: work/pics/raw holds 750 MB of extracted pictures on C: - can be deleted any time (re-extract with
  tools/cvm.py).
- Next: picture translation (start with status, schedule, date, keyboard); title credit; movies survey.

## 2026-12-20 - survey (done from the Claude app, before Claude Code started)
- Finished: disc layout read, main containers identified, script/text located and sized where possible, effort
  estimated. Everything found is in NOTES.md; the survey scripts are in tools/survey/.

## 2026-12-22 (later) - whole script translated, program text, word wrap
- Finished:
  - All 50 script batches translated (11,437 lines, A/S/B/T), every file passes tools/fit.py (0 errors).
    Term consistency pass started (Rinrin unified; glossary extended). Workbook: script/Ayanami_script.xlsx
    (tools/script_xlsx.py).
  - Learned words (op 0x74) now go in English too.
  - Program text: 1,049 strings found (items, dictionary words, stats, Rei's talk lines, mental-care menus,
    memory card). tools/progtext.py re-lays them with every pointer moved; tools/progfit.py checks.
    P1 (items/words/stats) and P3 (talk/memory card) translated; P2 (mental care) in progress.
  - New English word wrap inside the game (tools/wordwrap.py replaces the Japanese line breaker): proven in
    game (captures/t5: lines break at spaces).
  - Kanji window of name entry switched off; its 7 KB table holds the extra English bytes.
  - Picture formats (ACS/TEX) being decoded by a helper (tools/pics.py, docs/pictures.md).
- Learned: English program text is ~15-30% bigger than the Japanese; small slots fragment -> best-fit packing
  + one big extra area. The mental-care replies are built from pieces at run time (see script/mental_tree.txt).
- Didn't work: run with Start pressed too early stayed on the title (timing); re-run with screenshots of the
  title and menu.
- Next: test the full English build in game (boot, first scenes, name entry, menus); English name entry
  (single-byte letters on the letter board); pictures; movies (subtitles), title credit; review.
- For the user to decide (nothing blocking): repo name at release; Yosshaman's name.

## 2026-12-22 - milestone 1 done, milestone 2 mostly, translation started (unattended session)
- Finished:
  - Disc = Redump SLPM-65334 exactly (CRC32 BFA12E9D).
  - Shared PS2 tools copied from Oh My Goddess (tools/ps2, capture, re); private PCSX2 (port 28144) boots the game.
  - tools/cvm.py: DATA.BIN list/extract/rebuild (identical round trip). tools/build.py: test_j.iso in ~2 s.
  - Ghidra project with the program's own symbol names; script interpreter decoded.
  - tools/scd.py: all 4 scripts parse and rebuild identically; tools/export.py: 11,437 distinct lines,
    50 batches; tools/fit.py checker; tools/scdtext.py puts English in (wrap + extra boxes).
  - English shows in game, proportional letters, our line breaks, speaker labels (captures/t2-t4).
  - docs: GLOSSARY, translation_brief, DECISIONS, NOTES rewritten.
  - Translation: batch 001 done (pilot, reviewed), helpers on 002-019.
- Learned: R0-R3 and $0-$7 are substitution codes even inside English (avoid). The font already has
  proportional ASCII.
- Next: remaining batches 020-050; program text (items, word dictionary, menus, memory card); name entry
  (Japanese keyboard -> English letters); pictures survey; movies survey (speech?); title credit.
- For the user to decide: nothing blocking. Repo name still to confirm at release.
