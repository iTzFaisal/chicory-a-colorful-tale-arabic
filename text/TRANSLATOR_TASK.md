# Task: translate one chunk (you were given its number NN)

Translate `text/chunk_NN.json` of the game "Chicory: A Colorful Tale" from English to Arabic for a fan localization.
Work from the repo root. chunk files are git-ignored: search tools skip them, open them by full path.

1. Read fully, in this order: `text/GUIDE.md`, `text/story_notes.md`, `text/glossary_names.json`. Then look up every speaker code of
   your chunk in `text/characters.json` (print only those entries).
2. Read the WHOLE chunk before writing. Entries: `id`, `en`, `sp` (speaker), `note` (developers' explanation, trust it),
   `pg` (player-gender hint). Neighbouring lines are one conversation: decide who speaks to whom, then translate the
   conversation as a whole so that it flows, with each entry in step with its English.
3. Write `text/ar_NN.json`: `{"id": "Arabic", ...}`, UTF-8, every id, same order. Use the file-writing tool, never a shell
   heredoc and never a script that generates translations. For a long chunk write parts `work/tr/NN_a.json`, `_b`, ... and
   merge them with a small Python script.
4. Run `PYTHONUTF8=1 uv run tools/check.py NN` until 0 errors. Read the warnings and fix the real ones.
5. Reread your Arabic once from start to end as a player would: wrong gender, stiff or literal wording, lost jokes, names not
   from the glossary, a present-tense verb or imperative said to the player without `{g:}`. Fix.

Touch nothing else (no commits, no edits to other text files or tools). To see how another chunk translated a phrase, look into existing `text/ar_*.json`.
Reply in under 15 lines: entries done, errors, new recurring terms you had to choose (English = Arabic), doubtful genders or lines.
