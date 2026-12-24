# Chicory: A Colorful Tale (Switch) Arabic mod

Title `0100DEC01622A000`, game version **1.0.4** (v262144), build id `5D58CE70122F7024CA79114E036239B3A020CF34`. Replaces
**English** with Arabic: all text, fonts, title logo, right-to-left layout. Mod name `iTzFaisal-Arabic`.
Delivery: `romfs/game.win` + `romfs/data/text.csv` + one ExeFS IPS, released as binary patches + a one-click installer (the
built files hold game data: never publish `dist/iTzFaisal-Arabic`). Follow `text/GUIDE.md` for any text.

Released: v1.0 at `iTzFaisal/chicory-a-colorful-tale-arabic` (zip sha256 `6f7ca260...bf98a895`). `REDDIT_POST.md` + `work/reddit/` are local only.

## Running the tools
Run from the repo root with `uv run` and `PYTHONUTF8=1`. Write scripts containing Arabic or backslashes with a file tool,
not shell heredocs.
```sh
uv run tools/build_mod.py [--only text|win|exefs] [--test F.json]   # -> dist/iTzFaisal-Arabic
uv run tools/check.py [NN]                                          # must show 0 errors (67 warnings are accepted)
uv run tools/build_logo.py [--sheet work/logo.png]                  # title logo (build_mod runs it too)
uv run --with ziglang tools/exefs_patch.py --compile                # after editing rtl_hook.c -> rtl_hook.bin/.json
uv run --with unicorn tools/test_rtl_hook.py                        # unit test of the hook
uv run --with bsdiff4 --with pycryptodome --with cryptography --with lz4 python tools/make_patches.py
                                    # dist -> patches/ (committed), proves that the installer rebuilds dist (about 2 min)
uv run tools/build_release.py                                       # -> dist/Chicory-A-Colorful-Tale-Arabic.zip
uv run tools/disasm.py fn|xref|names ...                            # annotated disassembly of the game program
```

## Data flow
- `work/rom` (dump) -> `text/chunk_NN.json` (git-ignored, game text) -> `text/ar_NN.json` -> `dist/`. 27 chunks, 11,744 ids.
- Ids are the `lineID` column of `text.csv`. Edit `text/` or `tools/`, never `dist/`. `work/` is git-ignored.

## Formats and engine
- GameMaker YYC (no CODE chunk): data changes through UndertaleModTool (`tools/utmt/*.csx`), logic only through ExeFS.
- `text.csv` header must stay `English`: renaming the column hangs the boot.
- Markup: `{tag}`, `|` pause, `#` or `\n` line break, `~` new bubble, `_` no-break space, `$` splits gender variants.
- Text ships in logical order as presentation forms; hooks reorder finished lines. Tanween is dropped by the shaper.
- `gendered_language()` is patched to true, so the game asks for the gender and uses `masc$fem$neutral`. The game cuts
  `{g:}` options at the first space; `expand_gender()` in `textcsv.py` turns such lines into full `$` variants.
- Hooks (`rtl_hook.c`, addresses in `exefs_patch.py`): line splitter, `draw_text_animate` (positions mirrored letter by
  letter), name entry slots, and the letter-by-letter effects: `draw_text_wiggle` mirrors positions, title and overlay
  mirror the index given to `string_char_at`. The other `string_char_at` sites only parse text.
- `<` and `>` are mirrored by the hook: see GUIDE.md before touching arrows.
- The logo sits on its own new texture page, so the patch carries no game art.
- Temple inscriptions (`objHiddentext` in `level_data`) have fixed places and angles: 13181-13184 form a circle, graffiti
  covers words of 13119, 13143 and 13168. Rules in GUIDE.md.
- Clothing names 12582-12722 must stay unique; colour names 12556-12579 masculine and indefinite.
- `ɵ` and `|` reported as missing from the fonts are harmless.

## Testing in the emulator
- Run the installer only with `--emu-dir work/eden_test/user` or `--out`: by default it writes into the user's own Eden.
- Isolated Eden only (`work/eden_test`). `bash work/run.sh 56` deploys `dist` and boots; `work/ctl.py` drives;
  `work/sheet.py a b c` makes a contact sheet. Read a screenshot only after the command that takes it has finished.
- Keys: a/d/w/s left stick, i/j/k/l right stick, t = ZR (paint), c = A, m = +. d-pad and L/R do nothing in the pause menu.
- **Teleport**: the save `_playdata` is x, y, z doubles + JSON flags + player position + more. `bash work/go.sh Z_X_Y PX PY
  flag=value ...` writes a save from `work/save_a.bin`, boots and continues; then `ctl.py d:3 5` walks right into "continue".
  Rooms and object positions are plain JSON in `work/rom/level_data`. `progress` 2 or more is after the brush.
- To see painted-only text, put a `level_data` with `visible: "1"` on `objHiddentext` into `dist` for the test and DELETE it after.
- Pressing A on the name row opens a keyboard dialog scripts can't close: restart.
- Checked in game: title, options, credits, name entry, gender question, opening to the brush, item popup, bubbles, choices, text
  effects, area titles, signs, phone booth, post office, clothing menu, temple inscriptions.
- Not checked in game: most of the story after the opening, map and brush-style tabs, bard's song, mountain song, endings.
- `work/eden_test` holds copied keys: delete it when finished (only that folder).
