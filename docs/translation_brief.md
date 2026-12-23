# Translation brief - for helpers and for reference

Game: *Shinseiki Evangelion: Ayanami Ikusei Keikaku with Asuka Hokan Keikaku* ("Ayanami Raising Project with Asuka
Supplementing Project", PS2, Broccoli/Gainax 2003). A raising simulation in the Evangelion world: the player is a
young male NERV officer, newly made Second Lieutenant (三尉) and appointed by Commander Ikari as Rei's (or, in the
second scenario, Asuka's) guardian/supervisor for a year. He lives near her, sets her weekly schedule (school,
lessons, NERV tests, work, rest), talks with her, buys her things, and goes through the TV series' Angel battles with
her. Many small daily scenes, gentle comedy, parody skits (the hero "Yosshaman"), festivals, dates, and endings.
Rei starts distant and wordless and slowly opens up; Asuka is proud, loud and touchy.
Work folder: the project folder (this repository).

**Only write your own `script\en\NNN.json` file(s)** (NNN = your batch numbers). No emulators, no disc builds,
don't edit tools, the glossary or any other file. Don't touch other project folders.

## Input
`script\batches\NNN.tsv` (UTF-8, tab-separated): id, kind, label, speaker, voice, japanese.
- Lines are in story order, grouped by script label (one label = one scene or one reaction set). Read the
  neighbouring lines for context: many labels are sets of alternative reactions (different moods, stats).
- kind `msg` = a message in the text box; `choice` = a menu choice; `word` = a single word Rei learns/uses.
- speaker = who talks (Japanese; empty = narration). **Translate only the japanese column**: the build adds the
  speaker label itself (`Rei: "..."`), so do not write the name or quotes around a speech.
  Speaker `\1` = the player (his surname). Narration (empty speaker) is written as plain sentences.
- Narration lines that contain a whole quoted speech (e.g. `「ありがとう…\1、\2…」`) keep their quotes: `"..."`.

## Output
`script\en\NNN.json`, UTF-8 JSON object: `"_notes": "one line: what this batch covers"`, then `"ID": "English"`
for **every** id of the batch. Escape `"` as `\"`. If the file exists, keep its entries.
- No line breaks: the build wraps the text and splits long messages over several boxes. (Japanese `\n` = ignore.)
- A message box holds about 120 letters (3 rows of ~40). Aim to stay within one box where the Japanese is one
  box (it nearly always is); two boxes are acceptable for long speeches. Never pad.

## Codes: copy them exactly (the checker compares them); order may change if English needs it
- `\1` player's surname, `\2` player's given name ("自分は\1\2と言います" -> "My name is \2 \1.")
- `\3` the player's money, `\4` a price/number: "\4円" -> "\4 yen"
- `\i` an item's name, `\d` a dress's name (from the game's item list, English, no article: write "the \i" if needed)
- `$0` ... `$7` a word from Rei's/Asuka's vocabulary (a noun/adjective the player taught her, English): keep
- `R0` ... `R3` a number (stats, counts): "シンクロ率がR0になりました" -> "Sync ratio is now R0."
- So never write a capital R directly followed by 0-3, a `$` followed by 0-7, or a backslash, except as these codes.

## Fit (check with `python -X utf8 -I tools\fit.py script\en\NNN.json`; run it and fix every problem)
- Plain ASCII only: A-Z a-z 0-9 space . , ' " ! ? - : ; ( ) & / % +. No curly quotes, no em dash (write " - " or
  "--"), no "…" (write "..."), no accents, no full-width characters. 「」『』 = " ", ～ drop, ♪ drop.
- `choice`: at most 24 letters (menus are narrow). `word`: one short word or phrase, at most 16 letters, lower case
  unless a name.

## Style
- Natural, lively English like the ADV Films English release of the TV series (dub and subtitles): plain,
  idiomatic, not stiff. Names and terms: docs\GLOSSARY.md (ADV wording: "Angel", "AT Field", "Unit-01",
  "the Commander", "Captain Katsuragi"). A name or term not in the glossary: choose the ADV form if there is one,
  else romanise simply; list it in your report.
- Voices:
  - Rei: quiet, flat, formal, few words; many ellipses ("...Yes.", "I don't know."). She calls the player
    "Lieutenant" (三尉). As she warms up she becomes softer, sometimes shyly playful; keep her terse.
  - Asuka: loud, proud, bossy, quick to insult ("Stupid Shinji", "idiot", "pervert"), German exclamations sparingly
    ("Mein Gott!" only where the Japanese has an exclamation of that kind). Calls the player "Lieutenant" or
    "you" (あんた = a rude "you"). Calls Rei "Wondergirl" for ファースト/優等生.
  - The player (\1): a friendly, earnest young officer, a bit clumsy; casual with Rei/Asuka ("Hey", "Good job").
  - Misato: cheerful, teasing, beer-loving, serious in battle. Ritsuko: dry, scientific. Maya: earnest, calls
    Ritsuko "Sempai". Gendo: cold, few words. Fuyutsuki: calm, old-fashioned. Kaji: easy-going flirt. Toji:
    brash Osaka-style ("Yo", "man"). Kensuke: military otaku. Hikari: proper class rep. Shinji: hesitant.
  - Battle lines (operators, Misato): crisp military radio style ("Target confirmed!", "Pattern blue!").
- ！！ = "!!", ！？ = "!?", …… / … = "...", ー stretched words = "Ahhh", "Nooo". Keep stammers ("W-what?").
- Honorifics -さん -くん -ちゃん -様: drop ("Asuka様" from her henchmen = "Lady Asuka"). 先生 (teacher) = "sir"/
  "ma'am"/"Teacher" as fits; ノーベル賞の先生 = "the professor".
- Japanese things: keep them simple and clear (年越しそば "New Year's Eve soba", 初詣 "the first shrine visit of the
  year", お雑煮 "zoni soup"); no translator notes.
- Song lyrics (if any): write `null` and say so in your report.

## Added after the first batches
- Some Japanese cells contain a line break (the original has two rows); translate the whole thing as one line.
- Player's thoughts `\1（…）` (narration that starts with the name code): write `\1: (thought)`.
- Narration with no speaker stays narration; don't invent a speaker label unless the Japanese shows one in the text.
- Check docs/GLOSSARY.md "Chosen in translation" before naming anything (e.g. 発令所 = Command Center, 三佐 = Major).
