# Technical notes - Ayanami Ikusei Keikaku with Asuka Hokan Keikaku (PS2, SLPM-65334)

First survey 2026-12-20 (from the Claude app, scripts in tools/survey/). Claude Code work from 2026-12-22.

## Disc (checked 2026-12-22)
- Exact match with Redump "Shin Seiki Evangelion - Ayanami Ikusei Keikaku with Asuka Hokan Keikaku (Japan)"
  SLPM-65334 (same image listed for SLPM-66097 Broccoli Best): 1,412,333,568 bytes, CRC32 BFA12E9D,
  MD5 ad5555610e3fcdc679b416b1022852f0, SHA-1 721cf6b2670a300ad849d44e0c71faae946d95eb (libretro's copy of the
  Redump database). DVD-5, 689,616 sectors, ISO9660 + UDF bridge.
- SYSTEM.CNF BOOT2=cdrom0:\SLPM_653.34;1, VER 1.05, NTSC. Files: SLPM_653.34 (LBA 797), MODULES\ (IRX),
  DATA.BIN (LBA 1946, 1,355,896,832 bytes), DUMMY2.DAT (LBA 664005 = right after DATA.BIN, 52,428,800 bytes of
  random filler, read by nothing).
- tools/build.py: copies the original to test_j.iso, patches DATA.BIN inside it; files that grow go after the
  CVM's end, into DUMMY2's sectors (DUMMY2 starts later, shrinks): no other file moves. Empty build = identical.

## DATA.BIN = CRI CVM ("CVMH", ROFSBLD Ver.1.43) - tools/cvm.py
- 0x1800-byte header, then a plain ISO9660 image (2048-byte sectors, 1,746 files, all in the root, no UDF).
  Header (big-endian): 0x20 whole size, 0x808 whole - 0x80C ("ZONE"), 0x834 ISO size. The 'A' table at 0x1000 is
  copied unchanged. The game opens files by name (CRI ROFS reads the directory): moved files load fine (tested).
- Rebuild without changes = byte-identical. Replaced file: in place if it fits, else appended after the ISO end.
- Files: TEX 1,370, ACS 298, SFD 63 + SAMPLE.SFD, CI.SFD, EVA_OP.SFD (opening, 70 MB), STAFF.SFD (42 MB),
  BM0301-BM2206 (61 battle movies); AFS: ALL_BGM, ALL_VOICE (281 MB), EVENT_SE; SCD: AYA, ASUKA, BATTLE, TITLE;
  DPF (KB, MM, SCD) = packs of ACS pictures ("64\0\0" header, names SCD_I0.ACS ... at 0x840); SAMPLE.PF (font);
  0FLIST.DIR = "voice.afs".

## Program SLPM_653.34
- One PT_LOAD: 0x100000 from file offset 0x80, filesz 0x164C00, memsz 0x199D80. $gp = 0x26C770 (.reginfo).
  .data 0x1ECA00, .rodata 0x21D940, .bss 0x265200. Built with CodeWarrior; **full symbol table** (13,343
  symbols, out/symbols.tsv: address, size, type, name). Ghidra project out/ghidra/aya (tools/re/*.bat).

## Scripts (.SCD) - tools/scd.py (parse, disassemble, rebuild identical)
- "SCR\0", u32 label count, u32 code start (16 + 16n), u32 0, labels {char name[12], u32 code offset}, code.
- CScriptPlayer::CommandProcess 0x1B6590: u16 opcode + operands, byte-aligned, LE. v = u16, a = u32 code
  offset (jump/call), s = u16 length + bytes (text incl. its 0). Operand table OPS in tools/scd.py (from the
  decompiled switch, 0x00-0x9A). 0x40 sets a jump table entry (va), 0x41/0x42 jump/call through it (v only).
  All four files parse to the end, every jump/label lands on an instruction, rebuild identical.
- Text ops: 0x0A message (20,844), 0x3D choice (vsa: index, text, target; 448), 0x74 word (vs; 65 words Rei
  learns). Others carry file names (0x0D/0x0E backgrounds, 0x13/0x14 faces, 0x87 battle objects ...).
- 0x0B = wait for a key, 0x0C = close the window, 0x1C v = play voice v, 0x08 v = window type, 0x09 open.
- Messages: "\r" first, then `NAME「speech」` or narration; \n = new row. EmbeddingString 0x1B5750 expands
  \1 player surname (0x28D9DF), \2 given name (0x28D9D1), \3 money, \4 number, \i item, \d dress, $0-$7 words
  (register slots), R0-R3 values. **It scans plain bytes: "R0"-"R3" and "$0"-"$7" in English would be replaced**
  (fit.py forbids them outside codes). Output buffer 512 bytes.
- TITLE.SCD `main`: if game flag 0 == 1 -> debug_menu (choices: from title, enable Asuka, straight to Rei, straight
  to Asuka, battle test, BGM tests, standing-picture test, staff roll).
- Distinct text: 11,437 ids (A 5,559 / S 5,716 / B 90 / T 72), 208,796 Japanese characters (speech only).

## Text drawing
- Message window CEvMsgWin (0x1D15A0..): Draw 0x1D1B00 sets scale 1.0 + break width 450 (type 0) or scale 0.8 +
  360 (type 1), then FontDraw_Puts. CFontDrawEx::Puts 0x1955A0: StrKinsoku (line breaker, breaks at \n or by
  width using a table at object+0xC0: [0] scale, [1+byte] = 13.0 per single byte, [0x101] = 26.0 double byte),
  then sceCccSJIStoUTF8 and CFontDraw::Puts -> Sony libpfont (scePFont*), pitch 2.0.
- Font SAMPLE.PF (libpfont): header u32 block count at 0x58, offsets at 0x5C. Block: +0x10 flags (bit 3 =
  per-glyph metrics), +0x1C/1E cell 26x26, +0x2C images (4 bpp, 352 bytes each), +0x30/34 ranges {first, last,
  map index, glyph base}, +0x3C u16 map, +0x44 metrics (16 bytes: 8 shorts; short 6 = advance). Block 0 = ASCII
  0x20-0x7E, proportional (i 5, a 12, M 13, . 4) -> English is drawn proportionally (seen in game, captures/t3).
  Block 1 = U+00A5, U+203E, half-width kana; blocks 2-3 kanji; 4 symbols/kana; 5 = private use F8D0-F8FF.
- Patch (tools/elfpatch.py): break widths -> 2048 (0x1D1B54, 0x1D1BC8) so StrKinsoku never re-breaks; our build
  wraps by real widths (tools/textfit.py: advance + 2, 450 units/row, 3 rows/box) and splits long messages into
  extra boxes (inserted 0x0B + 0x0A). Seen working 2026-12-22 (captures/t4). The window with a face is narrower
  but 450 units still fit; the window without a face is wider.
- Other SetKinsokuWidth callers: 0x1CBAD8 CKanjWindow::Draw (window switched off), 0x1D5418 CDialogWnd::Draw
  (dialogs, memory-card messages), 0x1D5A9C DispData (save slots). All go through StrKinsokuLine, so they use
  our word wrap too (no patch of their own needed).
- **Line breaker replaced** (tools/wordwrap.py at StrKinsokuLine 0x195F70): word wrap by real widths, limit =
  str_width / scale (450). The 2048-width patch was dropped. Proven in game (captures/t5).
- **90-letter cap**: CEvMsgWin::EndTextControl (0x1D1870) sets the shown-letter count to 90 when a message is
  complete (enough for any Japanese box). English boxes were cut after ~90 letters (captures/t6). Patched to 512.
- Typewriter: TextOutControl (0x1D18F0) shows single-byte letters at once, pauses only on double-byte ones.

## Program text (tools/progtext.py, progfit.py, mental.py)
- **Strings the code points to must stay put.** "selwin" (0x24D2B0, the choice window's picture,
  SelectWindowOpen 0x1CDD90 via lui/addiu) is also in a data table, so pack() moved it and reused its bytes:
  every choice window (Yes/No, debug menu ...) then failed to open (black screen / stuck, captures/t34-t41).
  progtext.code_refs() now finds addresses the code builds (lui + addiu/ori/load/store) and pack() leaves
  those strings in place. Proven: captures/t43 (Yes/No window shows).
- Japanese sentence pieces the code uses directly (not through tables, so not in program.json) are patched as
  BLOCKS in tools/elfpatch.py: 0x24EE68/70/80 stat change (が / 上がりました / 下がりました), 0x24D3E0 Rei's reply
  綾波「%s」, 0x24D3F0 「%s」%s (word + "...what is that?"), 0x24D3B0 “%s” (word as %s0). List of code-only
  strings: work/elfstrings_kind.txt kind C.
- PCSX2 save states are named by a checksum of the program file: after a program change copy the .p2s to the
  new name (boot briefly and save to learn it). The state's memory still holds the old program; small
  string changes can be tried by poking the new bytes (run.py poke). The scripts (AYA/ASUKA/BATTLE.SCD) are
  also held whole in memory from boot (seen in an EE dump at ~0xF5xxxx-0xFCxxxx), so script changes only
  show after a fresh boot or when poked into a state (tools/choicepokes.py does this for moved choice
  windows).
- 1,049 strings at 0x24CB68-0x258000, all reached through data pointers (none from code): string literals
  "@NNNN" (symbol sizes give the slots). Groups by pointer table: g_mentalCareKeyword 0x217B00 (dictionary
  words), stats 0x216980, mental-care tree 0x219EE0.. (Cat_XXXXXX = {question, list}; list entries
  {menu label, sentence piece, child}; last entry = reply template; MakeResStr 0x1CFFA0: %s0 word, %sN piece of
  menu depth N-2, %sp surname), Rei's talk pairs 0x21C2A0.., items g_GameItemInfo_Ayanami 0x21B440, memory card
  WarningMes 0x24F990.
- Re-laid with best fit into the strings' own slots + KanjiFontTb (0x217DF0, 0x1C9E bytes; the kanji window is
  switched off at 0x1CC668). English P1-P3: ~25.0 KB used, ~11 KB free.
- Name entry: FontTb 0x219B70 (4 boards x 96 two-byte entries: hiragana, katakana, kanji readings, letters);
  CEditLine::Add/Del (0x1CAB10/0x1CAB90) store 2 bytes per letter; limits 6 bytes (InputKeyboard 0x1B3BFC/
  0x1B3C0C); names stored at g_gameBuf+1 (given, 0x28D9D1, 14 bytes) and +0xF (surname, 0x28D9DF, 17 bytes);
  defaults 名無/次郎 at 0x24BF90/98 (g_InitialGameBuf). tools/nameentry.py: single-byte letters, auto lower case
  after a letter, 10 letters, Add/Del rewritten into the dead kinsoku helpers (0x195C00..0x195F38).

## Pictures (tools/pics.py, checked 2026-12-22; list of pictures with text: docs/pictures.md)
- No compression anywhere. Every picture on the disc (4,669 TIM2 pictures, 1,689 images) is TIM2 type 3 =
  32-bit RGBA, linear (not swizzled), no CLUT, 1 mipmap, picture header 0x80 bytes; alpha 0x80 = opaque.
- TEX file = TIM2: "TIM2", version 4, format 1 (file header padded to 0x80), u16 picture count at 6, u16 whole
  width/height at 8 (0 in a few, e.g. AD001, T_AE029, most TIM2 inside ACS). Big images are cut into tiles of
  at most 256x256, stored column by column (640x448 = 6 tiles 256x256, 256x192, 256x256, 256x192, 128x256,
  128x192). Width/height at 8 confirm that layout for every file that has them; without them the smallest
  tiles-per-column that fits is used - only OPTION.ACS opt0 (two 256x256) is ambiguous, and its FRM UVs put
  tile 1 to the right of tile 0 (512x256). GsTex0 TBP0 = 0 in all (no VRAM placement stored).
- ACS = "ACSF", u32 size, u32 entry count, u16 0x80 (header size), then entries of 0x1C bytes from 0x20:
  4-byte tag stored reversed ("\0XET" = TEX), name[16], u32 offset (from this ACSF), u32 size. Tags: ACS
  (nested ACSF, e.g. M_STAT.ACS = stat.acs + tri.acs), TEX (TIM2), FRM (sprite frames: per part screen x/y as
  s16, UV as floats 0-1, texture index = picture number in the TIM2; read from opt0.frm only), TXL (texture list: "TXL\0", names of the
  TEX used), ANM (animation). Loader symbols: CACSSpriteCreator::SetupACSFile 0x198B00, ACS_GetChunkData 0x193660.
- DPF = "64\0\0", u32 end of name table, u32 1, u32 count; entries of 0x20 at 0x840: name[16], u32 offset/64,
  u32 size. Members are ACS files (KB: COMMON HIRA ICHI INPT KANA KANJ KIGO; MM: M_SLC0-2; SCD: M_SCD0-1,
  SCD_HLP, SCD_I0-2).
- Brightness: nearly all art (CGs, faces, portraits, backgrounds, most UI) tops out at exactly 185 per channel;
  some UI (M_STAT, MAP, A_RM_OBJ) uses 255. Scaled by 255/185 it looks right; guess: drawn with a vertex colour
  of ~0xB0 (185 x 0xB0/0x80 = 254) - not checked in code. Keep the 185 ceiling when drawing replacements for those.
  `pics.py png --bright` and the contact sheets show the scaled version; plain `png` keeps stored values.

## Program text (first survey)
- Japanese strings in data 0x249000-0x258000 (~2,000 real: items + descriptions, Rei's word dictionary and
  mental-care lines with %s0, names, memory card messages); also kanji tables at 0x217FD1.. (name-entry keyboard,
  CKeyBoard / CKanjWindow) and the kinsoku table at 0x228F70. work/elfstrings.txt = raw scan.

## Emulator
- Private PCSX2 in captures/pcsx2 (copied from Oh My Goddess's, PINE 28144, hidden desktop "eva_ayanami_capture",
  BIOS SCPH-70004 v12). tools/run.py drives it. Boot: Sofdec/ADX logos, Broccoli, Gainax, opening movie, title
  (~60 s). Cold boot to the first scene: wait 5, ff on 30 s, ff off, Start, Circle (AYANAMI), Circle (NEW GAME),
  Circle... (captures/t2, t4).
