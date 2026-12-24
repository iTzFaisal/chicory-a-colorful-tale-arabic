# Chicory: A Colorful Tale -> Arabic: translation guide

Game: a gentle top-down adventure. A dog (named by the player) who cleans the Wielder Tower picks up the magic Brush when
all colour vanishes, and paints the world back while meeting animals named after food. It is funny and cosy on the surface;
underneath it is about impostor syndrome, depression, perfectionism and making art for yourself. All ages.
Register: simple, warm, correct fusha that sounds spoken: short sentences, everyday words, no heavy literary wording, no
dialect except the light touches named in story_notes.md. Not literal: a line must sound like something this character
would say. Jokes must be funny in Arabic; sad scenes stay plain and honest.

Read also: `text/story_notes.md` (plot, relations, who speaks to whom, jokes, speech quirks, lines needing care),
`text/characters.json` (speaker code -> Arabic name, gender, voice), `text/glossary_names.json` (FIXED names and terms).

## The player (codes Dog, objDog; {name})
The game asks the player for masculine, feminine or neutral, so Arabic can agree with the player:
- `{g:masc,fem,neutral}` inside a sentence: `هل أنت {g:مستعد,مستعدة,على استعداد}؟` Exactly 3 forms, ASCII commas between
  them (no comma inside a form), WHOLE words (never glue a prefix or suffix to the tag), no other tags inside.
- or three whole versions of the line split by `$`: `أنت رائع!$أنت رائعة!$كم تبهرني!` Repeat ALL tags, pauses, # in each version.
- Never both in one line. Order is always masculine, feminine, neutral.
- Used when the PLAYER is spoken to, spoken about, or speaks about themself (`أنا متعب`). Entries with `"pg": 1` needed it in
  French/Italian/Portuguese: a strong hint. Verify who is meant: many lines are between two other characters.
- FIRST try wording without gender (most lines): unvocalised `أنت، لك، معك، رأيت، شكرًا لك، فعلت، تريد`(m)... Note that present-tense
  verbs and imperatives do differ: `تريد/تريدين`, `انظر/انظري`, `اذهب/اذهبي`. Those need {g:} too when said to the player in
  dialogue. Good neutral tools: past tense, verbal nouns, `هل يمكنك`, `عليك`, `بإمكانك`, `هيا`, `لا بأس`, `ما رأيك`, `لنذهب`.
- Neutral form: an actual gender-free wording. If impossible, use the masculine there.
- Use it in dialogue only. Menus, options, tutorials and button prompts use plain masculine singular imperatives (اضغط، اختر).
- Never put a form that depends on {name}'s gender without one of these tools.

## Other characters
Gender from characters.json (`ar_gender` for they/them characters). The speaker's gender governs أنا + adjective; the listener's
governs أنت + verb. Groups: masculine plural. Player answers ("Dog" choices) are first person, short.

## Writing rules
- NO tashkeel except tanween fath (شكرًا، حقًا، جدًا). No kashida, except بـ/لـ directly before a tag, digit or Latin word.
- Arabic punctuation ، ؛ ؟ and . ! ... Digits 0-9. Straight quotes "...". No emoji, no invisible marks. Logical order.
- Stutter: repeat the first letter with the same `|-`: `W|-what` -> `م|-ماذا`. Growls, laughter, sounds: natural Arabic (هاها، آآه، إممم، أوه).
- CAPITALS: strength through word choice or `!`, not symbols.
- Button names (A, B, X, Y, L, R, ZL, ZR, +, -, WASD, ENTER), Joy-Con, Steam, brand names stay Latin.
- Credits: people's names stay Latin, job titles are translated.
- Gibberish digits, symbols, `......`, `?!`: copy (`?` alone becomes `؟`, `?!` -> `؟!`).
- Same English = same Arabic for UI words, item names and repeated lines (unless the gender differs).

## Format (tools/check.py)
- `{tags}`: keep every one, same count and spelling, placed at the matching Arabic words. They may sit inside a word; letters
  still join. `{shake}..{/shake}`, `{wiggle}`, `{color N}`, `{size N}`, `{quake}`, `{fade}`, `{font N}`, `{background}`, `{spirit}`, `{sound}` = effects;
  `{}` at the start = "line continues/interact again", keep it first. `{name}` = player's name, `{data x}`, `{0}` `{1}` = text or number
  inserted by the game (note tells what): write so that any value fits (gender, plural: `العدد المتبقي: {data temp1}` style if needed).
- `{hold}` in songs = one sung syllable; same number, split Arabic words at natural syllables.
- `|` = short pause while typing. Keep the rhythm: about the same number at natural Arabic break points, right after punctuation.
- `#` and `\n` (two characters) = forced line break: same number. `~` = next bubble. Other lines wrap by themselves: no breaks.
- Bubbles are small: stay within the length of the English (Arabic is usually shorter); over 130% only if unavoidable.
- `>` and `<` arrows stay on the same words' outer side: `This way to#Continue >` -> `من هنا إلى#المتابعة >`.
- Keep leading and trailing spaces.
- `/` in BardLyrics separates two sung lines: keep it.

## Decided after wave 1
Temple graffiti (13120, 13120x, 13127-13131, 13146) is drawn over fixed spots right of the line's middle: the word it replaces (الحقيقة, قلوب) must sit in the right half of 13119 and 13168, and 13127 must stay very short.
Ids 13182 and 13183 are swapped on purpose: they sit on a circle that Arabic reads counter-clockwise, and the main reading must be نبحث عن صلة في كل اتجاه.
Arrows `<` `>` are mirrored by the game hook: write `لعبة جديدة >` to get a left arrow at the left end, `< المتابعة` for a right arrow at the right end.
Kids (Beans' lost ones)=الصغار, their folks=أهلهم, hold the button=الضغط المستمر, artstyle=أسلوب (Brush Style=نمط), max hits=الحد الأقصى للضربات, extracting colors=استخلاص الألوان,
bard=منشد, grow brushes=زراعة الفرش, timelapse=التسجيل السريع, gender options=المذكر/المؤنث/المحايد, "Hey!"=أهلًا! or اسمع/اسمعي by tone, Um/Uh=إممم, Yeah=نعم/أجل (UI: نعم), Heh=هه, name ???=؟؟؟.
Quality bar: read `text/ar_01.json` (Basil, Beans) and `text/ar_12.json` (Grits, Guac) as examples of the wanted voice and of how rarely `{g:}` is needed when the wording is chosen well.
