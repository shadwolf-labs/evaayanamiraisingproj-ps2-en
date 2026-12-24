# Neon Genesis Evangelion: Ayanami Raising Project with Asuka Supplementing Project (PlayStation 2): English Translation

This is an English fan translation of *Shinseiki Evangelion: Ayanami Ikusei Keikaku with Asuka Hokan Keikaku*
(新世紀エヴァンゲリオン 綾波育成計画 with アスカ補完計画, Broccoli / Gainax 2003, SLPM-65334) for the Sony
PlayStation 2, by **shadwolf-labs**. It is a raising simulation in the style of *Princess Maker*. You are the
NERV officer in charge of Rei Ayanami, or of Asuka Langley Soryu, for a year. You plan her weekly schedule of
lessons, training and rest, talk with her, take her into town, and watch her grow while the Angels attack
Tokyo-3.

**Also known as:** Ayanami Ikusei Keikaku. **Platform:** PlayStation 2 (PS2).

**Current version: 1.0** (22 December 2026). Download it from [Releases](../../releases/latest).

## Screenshots

![Title screen](screenshots/title.png)
![Rei's room and the weekly menu](screenshots/rei_room.png)
![Dialogue](screenshots/dialogue.png)
![Asuka's stats](screenshots/status.png)
![An Angel battle](screenshots/battle.png)
![Asuka's room](screenshots/asuka_room.png)

## Translated

- Both stories: the Ayanami Raising Project (Rei) and the Asuka Supplementing Project (Asuka), with all their
  events, conversations, dream scenes, festivals, report cards and endings. That is about 11,400 distinct lines
  of script.
- The Angel battles: everything the NERV bridge crew and the pilots say.
- All game text, about 1,050 more strings:
  - menus, schedules, lessons and jobs
  - stats and the mind, body and spirit chart
  - shops, items and costumes
  - save, load and memory card messages
  - the name entry keyboard, with English letters
- Pictures: the title logo, redrawn in English in the original's style, as well as all menus, the calendar,
  the stat screens, the battle displays, the shops and the Angel title cards.
- Ending staff roll: English cast and staff names.
- "Translation by shadwolf-labs" on the title screen.

Names and terms follow the ADV Films English release of the TV series: Rei Ayanami, Asuka Langley Soryu,
Shinji Ikari, Misato Katsuragi, Ritsuko Akagi, Gendo Ikari, Kozo Fuyutsuki, Ryoji Kaji, Maya Ibuki, Makoto
Hyuga, Shigeru Aoba, Toji Suzuhara, Kensuke Aida, Hikari Horaki, Kaworu Nagisa and Pen Pen, as well as NERV,
SEELE, the Angels, the AT Field and the Evas.

The player's name can be up to 12 letters long.

## Patching

The patch applies to the Redump image of the game. The Broccoli Best reprint (SLPM-66097) is the same image,
so it works for that too.

| Your copy (Redump) | Patch |
|---|---|
| `Shin Seiki Evangelion - Ayanami Ikusei Keikaku with Asuka Hokan Keikaku (Japan).iso` | `Evangelion.Ayanami.Raising.Project.English.v1.0.xdelta` |

Apply it to the `.iso` with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher) or another xdelta
patcher. The patcher refuses a file that is not the right image.

Checksums of the `.iso` before patching (Redump):

| Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|
| 1,412,333,568 | BFA12E9D | ad5555610e3fcdc679b416b1022852f0 | 721cf6b2670a300ad849d44e0c71faae946d95eb |

The patched image is the same size as the original and fits a single-layer DVD. For the checksums of the
patched image, see the release's `README.txt`.

The patched game is meant to run on a real PlayStation 2, burned to a disc or through the usual loaders, and in
emulators such as PCSX2.

## Known limitations

- The copyright lines on the title screen are left as in the original.
- Japanese lettering that is part of the artwork itself (signs and posters in the backgrounds and event
  pictures) is left as it is.
- Songs and the Broccoli sound logo are not subtitled. The battle movies have no speech.
- A few staff members have no published English reading of their names. For them, the usual reading of the
  kanji is used.

Reports are welcome in [Issues](../../issues).

## Building from source

The tools in [`tools/`](tools/) rebuild the translation from your own copy of the game. They need Python 3,
Pillow and numpy, on Windows (the picture lettering uses the Windows fonts Bahnschrift, Segoe UI, Arial and
Times New Roman). This repository contains no game data.

1. Put the Redump `.iso` in the project folder under the name given in [`tools/game.py`](tools/game.py).
2. Extract the disc files to `work/disc` with
   `python -I tools/ps2/disc_extract.py "Shin Seiki Evangelion - Ayanami Ikusei Keikaku with Asuka Hokan Keikaku (Japan).iso" work/disc`.
3. Unpack the game archive with `python -X utf8 -I tools/cvm.py get work/disc/DATA.BIN work/data`.
4. Run `python -X utf8 tools/build.py`. It builds `test_j.iso`.
5. Run `python -X utf8 tools/release.py v1.0`. It makes the patch in `work/release/`.

[`NOTES.md`](NOTES.md) lists this game's formats and addresses.

## Credits

- Translation and hacking: shadwolf-labs.
- *Neon Genesis Evangelion* © GAINAX / Project Eva. · TV Tokyo, © 1997 GAINAX / EVA Production Committee;
  game © 2001, 2002, 2003 GAINAX, © 2003 Broccoli.

This is an unofficial fan project, not affiliated with the rights holders. Please own the original game.

## Version history

- **1.0** (2026-12-22): first release.
