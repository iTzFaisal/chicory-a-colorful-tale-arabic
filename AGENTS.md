# <Game> (Switch) Arabic mod

<!-- Project memory for future sessions. Keep it current: commands, data flow, what breaks. Update it at the end of
     every phase and before any session may end (usage limits hit mid-work in three projects). -->

Title `<TID>`, game version **<X>**. Replaces **<English|Spanish...>** with Arabic: <text, fonts, sprites...>.
Mod name `iTzFaisal-Arabic`. Delivery: <loose files | patch-layer archive <name> | patches + installer>, because
<loose-file test result>. Follow `text/GUIDE.md` for any text.

## Running the tools
- Run from the repo root with `uv run` and `PYTHONUTF8=1`. Write scripts containing Arabic with a file tool, not
  shell heredocs.
```sh
uv run tools/extract_text.py         # work/rom -> text/en.json
uv run tools/build_mod.py            # -> dist/iTzFaisal-Arabic   (parts: <...>; release: <exact flag>)
uv run tools/check_ar.py <exact options for this game> text/ar_*.json   # must show 0 errors
uv run tools/preview.py out.png "<نص>"     # renders through the built font like the game
```

## Data flow
- `work/rom` (dump, game version <X>) -> `work/x` (extracted) -> `text/en.json` -> `text/chunk_NN.json` ->
  `text/ar_NN.json` (+ `text/fixups.json` `{"replace": [...], "id": {...}}`) -> `work/out` -> `dist/`.
- Edit `text/` or `tools/`, never `work/out` or `dist/`.
- `work/`, `text/en.json`, `text/chunk_*.json` are game content: git-ignored, never committed or published.
- `work/` must hold nothing that can't be regenerated: name lists, reference clones (fetch script), metric/box-width
  generators and hand-made tables live in `tools/` or `text/`.

## Easy to break
- Translations are keyed by <id scheme>. Changing extraction order or filtering silently attaches text to the
  wrong lines. New strings go into a new trailing chunk.
- Keep Arabic in logical order in JSON; the builder shapes and reverses. Don't pre-shape, and don't add RLM/LRM or kashida.
- Bulk edits of ar files: whole-word, idempotent, or use fixups.json instead.
- <engine specifics learned the hard way: spacing constants (measured how), cell/height limits, PUA range, wrapping>

## Testing in the emulator
- Isolated Eden only (`work/eden_test`, made by mkeden.py). Never automate the user's own Eden profile.
- Deploy: `python work/deploy.py --title-id <TID> --mod dist/iTzFaisal-Arabic --game "<nsp>" --wait <s>`; drive with
  `work/ctl.py`, screenshots in `work/shots/`. Local file paths: `work/LOCAL.md`.
- Key paths to screens: title `<keys>`; options `<keys>`; first dialogue `<keys>`; ...
- Checked in game: <...>. Not checked: <...>.
- `work/eden_test` holds copied keys: delete it when finished (only that folder).

## Lessons for the skill
<!-- symptom -> cause -> fix (how verified). Move each into the switch-arabization skill at the end of phases 2, 4, 6, 8
     and before a session ends, then tick it. -->
- [ ] <...>
