# Brief: the program's own text (P batches)

Read docs/translation_brief.md (style, names, ADV wording) and docs/GLOSSARY.md first: the same rules apply.
This text is inside the game program, not the scripts.

## Files
- Input: `script/batches/P1.tsv` (items: name then description; Rei's word dictionary: names and terms;
  stat names), `P2.tsv` (mental care), `P3.tsv` (Rei's talk lines and the player's answers; memory-card
  messages). Columns: id, group, rule, japanese ('|' = new row).
- Output: `script/en/P1.json` etc.: `{"_notes": "...", "P0001": "Knowledge", ...}` - every id.
- Check: `python -X utf8 -I tools\progfit.py check P1` - fix every ERROR.
- Plain ASCII; '|' = new row (only where the rule allows rows). No other control characters.

## Rules (column "rule")
- name: one row, short (item names, dictionary words, stat names). Stat names (P0001-P0013): keep to one
  short word or two (Knowledge, Intellect, Physical, Reflexes, Mental Wall, Sensitivity, Curiosity,
  Responsibility, Cooperation, Self-Image, Morals, Pheromones, Fatigue - check the glossary first).
- desc: item description, up to 3 rows with '|', each row about 26 letters at most (checker measures).
- msg: shown in the message window, the game wraps it; up to 3 rows of ~40 letters. %s0 = a word Rei has
  learned (a name, a thing, a place...), %sp = the player's surname. Keep every code.
- card: memory-card messages: keep "MEMORY CARD slot 1", "memory card (PS2)", "PlayStation 2" (the official
  English PS2 wording, e.g. "Checking the memory card (PS2) in MEMORY CARD slot 1. Do not remove the memory
  card (PS2), reset or switch off the console."). The game wraps; '|' forces a new row - use where the Japanese does.
- menu / piece: mental care, see below.
- Dictionary words (group table3) are names and terms Rei knows; they are slotted into sentences as %s0
  ("Lieutenant, have you seen %s0 lately?"). Use the glossary names; full names as "Rei Ayanami".
  Japanese さん after %s0 is dropped in English.

## Mental care (P2) - read script/mental_tree.txt first
Rei hears a word she doesn't know and asks; the player answers through menus (a tree). Each menu entry has a
**menu** text (what the player picks) and a **text** (a piece that goes into Rei's final sentence). The last
"menu: -" line of each list holds Rei's **sentence template** (or the next question). In a template:
%s0 = the word, %s2 = the piece chosen in the top menu, %s3 = the next menu's piece, %s4, %s5, %s6 deeper,
%sp = the player's surname. Example:
    [Cat_821000] Q: なにが必要？   menu: 体力勝負 / text: 体力勝負の ...   template: %s0は%s4%s3仕事
    (%s3 = piece from the parent menu: お金がもうかる)  ->  "%s0 is a job that %s3 and needs %s4."
    with pieces "pays well" / "physical strength".
English templates may use the codes in any order and may leave one out; write the pieces so that every
path through the tree gives a correct English sentence (a piece list shared by several parents has ONE
template). Where a menu label is also used as the piece (same Pxxxx in menu and text), you may give a
separate piece version with the key "Pxxxx+" (e.g. "P0153": "Morning" for the menu, "P0153+": "in the
morning" for the sentence). The checker accepts these.
Questions (Q:) and replies are msg rules. Rei's voice: short, quiet, ellipses ("..." for ・・・).
