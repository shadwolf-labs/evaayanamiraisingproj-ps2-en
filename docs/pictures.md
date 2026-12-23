# Pictures with Japanese text

Survey 2026-12-22 from the contact sheets (`python -X utf8 tools/pics.py sheets` -> work/pics/sheets/, 1,689
pictures from 1,370 TEX + 298 ACS + the 16 ACS inside KB/MM/SCD.DPF; index.txt lists sheet -> picture).
Formats: NOTES.md "Pictures". To look at one: `python -X utf8 tools/pics.py png NAME OUTDIR --bright`.
English suggestions follow docs/GLOSSARY.md; "(open)" = not in the glossary yet, settle before drawing.
Not checked picture by picture (no text expected): standing portraits AS_/AY_ (sheets 8-16), face icons F*
(25-32), album thumbnails T_* (35-41; only the two white placeholder cards below have text; a brightness scan found no others).

## A. Interface - must be translated (64 files)

| File (picture) | What it is | Japanese | Suggested English |
|---|---|---|---|
| M_STAT.ACS (stat.acs/m_stat.tex) | Status screen: stat name buttons | 知識 知能 身体能力 反射能力 精神防壁 感受能力 好奇心 責任感 協調性 自意識 モラル フェロモン 疲労 | Knowledge, Intellect, Physical, Reflexes, Mental Wall, Sensitivity, Curiosity, Responsibility, Cooperation, Self-Image, Morals, Pheromones, Fatigue (glossary) |
| M_STAT.ACS (tri.acs/m_tri.tex) | Status screen: triangle chart, three corner badges | 精神 / 知力 / 体力 | Spirit / Mind / Body (open; badges are ~40 px round) |
| M_DATE.ACS | Calendar date box + weekday plates | 月 日 (month/day); 月曜日 火曜日 水曜日 木曜日 金曜日 土曜日 日曜日 | "MM/DD" layout or "Month Day"; Monday ... Sunday (or MON ... SUN) |
| ITEM.ACS (it_win00) | Item window | 所持金 | Money |
| SHOP0.ACS ... SHOP7.ACS (sp_win00-07) | Shop windows (8) | 所持金 (all); SHOP2 header logo マツモトキヨシ, SHOP7 header コミックマーケット, SHOP5 header スフィアバレー (Dress & Casual) | Money; logos: Matsumoto Kiyoshi, Comic Market, Sphere Valley (real shop brands - open whether to touch logos) |
| SHP_OBJ.ACS (win_base) | Shop: stat effect labels (cut into pieces) | 知 能 / 反射能力 / 感受能力 / 好奇心 / 責任感 / 協調性 / 自意識 / 疲労 / モラル / フェロモン / 知識 / 身体能力 / 精神防壁 | same stat names as M_STAT |
| OPTION.ACS (opt0.acs/opt0.tex) | Options screen labels | 出力設定, BGM, 効果音, 音声, 小 中 大 (STEREO MONO, EXIT, OPTION already English) | Output, Music, Sound FX, Voices, Low / Mid / High |
| SL_0.ACS (sl_0) | Save/load slot plates | レイ 月 日 / アスカ 月 日 | Rei / Asuka + date ("MM/DD") |
| SCD.DPF / SCD_HLP.ACS | Weekly schedule: activity names (category + activity) | 学校; 知力 メンタルケア, 知力 個人授業, 知力 予習; 体力 筋力トレーニング, 体力 スカッシュ, 体力 ダンス; 精神 弓道, 精神 座禅, 精神 合気道; 感性 絵画・演奏, 感性 美術鑑賞; シンクロテスト; 戦闘シミュレーション; 外出; 入院; 試験; 映画館; 遊園地; 海水浴; 看病; 休息; 補習 (SECRET already English) | School; Mind: Mental Care, Private Lesson, Study; Body: Weight Training, Squash, Dance; Spirit: Archery (Kyudo), Zen, Aikido; Sensitivity: Art & Music, Art Appreciation; Sync Test; Combat Simulation; Outing; Hospital; Exam; Cinema; Amusement Park; Beach; Nursing; Rest; Extra Lessons (all open; must match the schedule text in the script) |
| SCD.DPF / M_SCD0.ACS | Weekly schedule: weekday badges | 月 火 水 木 金 土 | M T W T F S (or MON...SAT; badges ~20 px) |
| KB.DPF / HIRA.ACS, KANA.ACS, KANJ.ACS, KIGO.ACS | Name-entry keyboards (4 boards) | tabs ひら カナ 漢字 記号; buttons 削除 決定 終了; grids of hiragana / katakana / kanji readings; KIGO = digits, A-Z, symbols | tabs e.g. ABC / abc / Sym (open); Delete / OK / End. The letters drawn on the boards must match FontTb 0x219B70 (NOTES.md "Name entry"; tools/nameentry.py switches to single-byte letters and turns the kanji window off) - redraw the boards to match whatever that ends up typing; KANJ may become unused |
| MAP.ACS (map2.acs/map2.tex) | Town map: place buttons (two states each) | 公園; マツモトキヨシ (DRUG STORE); コミックマーケット; スフィアバレー (Dress & Casual) | Park; Matsumoto Kiyoshi; Comic Market; Sphere Valley (others already English: TSUTAYA, GAMERS, MOVIE TICKET GUIDE, TOKYU HANDS, DINER, animate) |
| B_STTS00.ACS / B_STTS01.ACS / B_STTS02.ACS | Battle: Eva status plates | 零号機 / 初号機 / 弐号機 (big kanji left of HP/ATK/DFN) | Unit-00 / Unit-01 / Unit-02 |
| H034 ... H049.TEX (16) | Angel attack title cards (full screen) | 第三使徒 サキエル 襲来; 第四使徒 シャムシェル 襲来; 第五使徒 ラミエル 襲来; 第六使徒 ガギエル 襲来; 第七使徒 イスラフェル 襲来 (H038); イスラフェルの逆襲 第七使徒 (H039); 第八使徒 サンダルフォン 発見; 第九使徒 マトリエル 襲来; 第十使徒 サハクイエル 襲来; 第十一使徒 イロウル 襲来; 第十二使徒 レリエル 襲来; 第十三使徒 バルディエル 襲来; 第十四使徒 ゼルエル 襲来; 第十五使徒 アラエル 襲来; 第十六使徒 アルミサエル 襲来; 第十七使徒 カヲル 襲来 | "The Third Angel / SACHIEL / Attacks" style, same layout (big name, small number): Sachiel, Shamshel, Ramiel, Gaghiel, Israfel, "Israfel Strikes Back", Sandalphon "Discovered", Matarael, Sahaquiel, Ireul, Leliel, Bardiel, Zeruel, Arael, Armisael, Kaworu (ADV spellings; check against GLOSSARY / EVANGELION_OVERVIEW.md) |
| STAFF00 ... STAFF21.TEX (22) | Staff roll pages (text on art) | job titles and names: キャスト, PC版スタッフ, "PlayStation2"版スタッフ, 原画, 脚本, 音響監督, 監修, 監督, プロデューサー, 企画・制作 GAINAX, 製作・販売 ブロッコリー, オープニングテーマ「残酷な天使のテーゼ」, SPECIAL THANKS ... | Cast, PC Version Staff, PlayStation 2 Version Staff, Key Animation, Scenario, Sound Director, Supervisor, Director, Producer, Planning & Production, Production & Sales, Opening Theme "A Cruel Angel's Thesis" ... (names romanised; a full per-page list when we do them) |
| T_AE056.TEX | Album thumbnail, placeholder card | 主人公におんぶしてもらうアスカの絵 | "Picture: Asuka riding piggyback on the hero" (only if the album shows it) |
| T_ED022.TEX | Album thumbnail, placeholder card | Ending ゲーマーズ店長アスカ | "Ending: Asuka, Gamers Store Manager" |

Title / logo (keep the logo art - project rule; only "Translation by shadwolf-labs" is added on the title screen):
LOGO.ACS (logo), TITLE0.ACS / TITLE1.ACS / TITLE2.ACS (title0-2: logo + copyright line
"©BROCCOLI2003 ©GAINAX/Project Eva.・テレビ東京 ©1997GAINAX/EVA製作委員会 ..."), TITLE_0.TEX. The copyright line is
a legal notice; leave it (open: user may want "TV Tokyo" / "EVA Production Committee").

Already English (nothing to do): TITLE_PT (NEW GAME / LOAD / ALBUM / AYANAMI / ASUKA / SYSTEM LOAD / PRESS START
BUTTON), MM.DPF M_SLC0-2 (System, Talk, Status, Town, Goods, Schedule, Costume, Save, Cancel, Load, Title, Option),
DIALOG (OK NO YES), ALBUM / ALBM_BG (Ending, Event, Exit), SCD_I0-2 + M_SCD0 icons (SECRET, EXIT, OK, CANCEL),
B_MK* (3rd ANGEL ..., EVA-00 ...), B_EV* captions (OBJECT, FROM Optical Observation Site ...), B_MP* (LIVE),
SFD_ADX (logos).

Too small to read (leave): B_STTS03 ... B_STTS18 (Angel data plates) have four ~5-pixel lines of Japanese under "HP".

## B. Japanese in the artwork (signs, props) - optional

Usually left as is in fan translations; listed so the user can decide. Event CGs (AB/AC/AD/AE/AM/ED), backgrounds (H), battle stills (B_EV/B_MP).

| File | What | Japanese seen |
|---|---|---|
| H004.TEX | City street | building banner ただいまバーゲン開催中！ ("Sale now on!") |
| H011.TEX, H022.TEX | Cinema entrance | キネマ第三新東京 (glossary: Kinema Tokyo-3) |
| H013.TEX | Hospital corridor | signs 第一外科 / 2階病棟 / 放射線診断科 レントゲン科受付 / 喫煙所 (Smoking Area) |
| AD003.TEX | Rei ending: quiz show | nameplate 綾波レイ, sign 世界… (cut off) |
| AE057.TEX | Asuka at GAMERS | 店長オススメ、期待の新作！！ ("Manager's pick - hot new release!") |
| AE017.TEX | Asuka in plug | 音声 SOUND ONLY (anime-style) |
| AC001.TEX | NERV ID card | アヤナミ レイ (with REI AYANAMI) |
| AC005.TEX, AE107.TEX | Report cards | 通知表, 平成27年度, 教育目標, 第3新東京市立第壱中学校, 第2学年A組, 綾波レイ / 惣流・アスカ・ラングレー |
| AC026.TEX | Notebook "my poem" | 2-A 綾波レイ |
| AC009.TEX | Souvenir box | brush lettering (unclear, a sweets name) |
| AC010.TEX | Pennant | おきなわ (Okinawa) |
| AC011.TEX | Sports day | banners 赤 必勝 ... (Red team, certain victory) |
| AC031.TEX | New Year card | 賀正 |
| AC036.TEX | Periodic table | element names in katakana |
| AC039.TEX | Hanging scroll | 心技体 |
| AC056.TEX | Movie ticket machine | small menu lines (チケット購入 ...) |
| AC060.TEX, AE112.TEX | Blackboard / notebook maths | 三角形ABC ..., [多項式]÷[単項式], [因数分解] |
| AD030.TEX | Burger shop menu | ハンバーガー チーズバーガー ダブルバーガー ホットドッグ |
| AM004.TEX | Food stall | ラーメン |
| AM044.TEX | Petting zoo sign | ふれあい… |
| AE052.TEX | Notice on a net bag | small print (unreadable) |
| AE031.TEX | Misato's sash | (partly hidden) |
| B_EV044.ACS, B_EV045.ACS | Battle still overlay | 第7使徒 甲 / 乙, 報告：NERV 科学調査分析部調査局2課 |
| B_EV112 ... B_EV116.ACS | MAGI vote screen | 提訴, 決議, 審議中 (as in the anime) |
| B_MP13.ACS | Battle map | 作戦行動予定図 (with OPERATING SCHEMATIC under it) |
