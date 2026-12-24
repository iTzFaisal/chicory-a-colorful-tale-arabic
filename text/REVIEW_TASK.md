# Review task

You are a senior Arabic editor. Another translator already did your chunks. Your job is to read EVERY line as a
player would and fix what is wrong or weak. Work from the repo root with `PYTHONUTF8=1`.

1. Read `text/GUIDE.md` fully, `text/story_notes.md`, `text/characters.json`, and skim `text/glossary_names.json`.
2. For each of your chunks NN read `text/chunk_NN.json` (English, speaker and developer notes) next to
   `text/ar_NN.json` (Arabic), from the first line to the last, in order. `python work/rev.py NN START END` prints
   them side by side (START/END are positions in the chunk).
3. Look for, in this order:
   - wrong meaning: idioms taken literally, sarcasm missed, a line that does not follow from the one before it;
   - wrong gender: of the speaker, of the one spoken to, or of the one spoken about. With `$` variants the order is
     masculine$feminine$neutral; check that the sides are not swapped and that no part of a line addresses the player
     with a gendered form outside `{g:}`/`$`. Imperatives, attached pronouns with verbs (تريدين), adjectives and
     participles about the player all count. Forms that are written the same without vowels (لك، عندك، رأيك) are fine;
   - grammar and spelling: hamza, ى/ي, ة/ه, case endings that show (أب/أبو/أبا, dual, sound plural), number agreement;
   - stiff or literal wording ("translationese"): rewrite it the way an Arabic writer would say it, simple and warm;
   - lines that split one sentence over several ids: they must join into a correct sentence in order;
   - names and terms that differ from the glossary.
4. Fix lines directly in `text/ar_NN.json` (edit only the values, keep ids, order and file layout). Only change a line
   when the new one is clearly better: do not reword good lines to your taste. Keep all tags and the `|` pauses.
   Do not edit chunks that are not yours; report problems there instead. Never write Arabic through a shell heredoc:
   use the edit tool or a script file you wrote with the file tool. Do not commit.
5. Run `uv run tools/check.py NN` for each chunk: 0 errors, and no new warnings.

Reply with (short): number of lines changed per chunk, the kinds of mistakes you found with the 5 most important
examples (id: before => after), and anything to decide across chunks. No praise, no full listing.
