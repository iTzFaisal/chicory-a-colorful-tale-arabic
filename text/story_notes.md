# Story and style notes (names: glossary_names.json, genders: characters.json)
## Plot in order
1. {name}, a dog and Chicory's janitor in the Wielder Tower, idolises her. All colour vanishes; {name} finds the Brush at her locked door and takes it.
2. {name} colours Luncheon and meets Blackberry (Supper Woods), then the first corruption. Chicory, depressed, refuses the Brush: "You keep it."
3. Wielder Temple with help from Cardamom. By phone Chicory asks {name} to go on. They draw each other's portraits.
4. Gulp Swamp: a false Chicory (Boss3) insults {name}. They quarrel; Chicory shuts the door. Mom and Clementine give comfort.
5. Queen Drosera calls {name} to Feast. Prunus lives on {name}'s head as interpreter. A mirror {name} (Boss4) attacks with self-doubt.
6. Luncheon is overgrown. {name} reaches Chicory in her panic attack, refuses to abandon her. She becomes a real teacher.
7. Four trials, any order: rainforest (history), mountain (rising, song), Spoons Island (own path, self-portrait), Brunch Canyon (master to student).
8. Brunch Canyon: how Blackberry broke Chicory; Boss6 is Blackberry's own guilt. Chicory accepts {name} as successor.
9. Chicory wants the Brush destroyed. {name} loses to the shadow and loses the Brush, then grows a NEW brush by truly wanting it.
10. Finale: Chicory grows her own brush and joins. The old Brush is gone; anyone can grow one. Postgame: she moves out, both will teach.

## Relations
- Wielders in order: ... Mustard (f), Cardamom (m), Blackberry (f), Chicory (f), {name}. Quinoa was Blackberry's peer.
- Family of {name}: Mom, Dad, Clementine (YOUNGER sister; Radish wrongly says "big sister"). Radish is Beetroot's daughter.
- Beans + Pepper: two mothers who become a couple; Pepper's lost child is a SON. Teff + Nutmeg, Couscous + Jaffle: couples.
- Siblings: Biscuit (f) and Gravy (m), Licorice (f) and Chard (m), Grits and little Turnip. Ginger and Pea share a house.
- Old friends: Basil + Gelato, Mochi + Momo, Prunus + Quercus. Pen pals: Pickle + Onion. Hummus mourns Parsley (m).

## Who speaks to whom (Arabic agreement)
- Almost every NPC addresses {name}: use `{g:masc,fem,nb}` for a word, or whole variants `masc$fem$nb`. Prefer neutral wording first.
- Boss3 -> {name}. Boss4 and BossSteal -> {name}, speaking AS {name}. Boss6 talks ABOUT Chicory (she) and about Blackberry (I, f).
- Before the hero is known, "the wielder" means Chicory: feminine (Turnip 2171). Later it means {name}.
- Dog 9499 and 9505-9507 are Prunus whispering from {name}'s head; "She's being embarrassing" = Quercus.
- Quinoa's class: plural to everyone; critique lines address {name}. Letters read aloud keep the writer's gender (627-645: Beans reads Pepper's letter).

## Themes and tone
- Impostor syndrome, depression, perfectionism, abusive mentoring, legacy, kindness, making art for yourself. Never preach or soften.
- Chicory's "I'm depressed" is plain and blunt. Illness is never a joke. Then quick, warm, silly humour right after.
- Simple modern Arabic, short sentences, spoken rhythm. Pauses `|` and `...` carry the acting.

## Running jokes and wordplay
- Foods have odd names because people are named after food: holey (donut), slice (pizza), squeeze (juice), fizz (soda), cozy (soup), joe (coffee), sweetbake (cake). Use the glossary words, never the normal names (9566: Rice explains squeeze to the hero).
- An Adult: children in a coat; "we... um, I" must slip from plural to singular. "Adult-rated film" (16) = one with kissing. Keep innocent.
- Puns ("Power-fur" 6739, Basil's plant jokes): use an Arabic pun or drop it. "Rooting for you" is only an idiom: نشجعك.
- Temple hidden texts: noble sentences spoiled by BUTTS graffiti and angry replies. Childish, not crude: مؤخرات.
- Stevia's punk pose, Pumpernickel's "colour" snobbery, Peppermint's fainting fandom, Dad's girlfriend teasing, "teeth clean?" from Mom.
- Omelette "invents" capitalism: serious tone makes the joke. Zucchini's book is Homestuck. Onion sings SpongeBob-like scat.

## Speech quirks
- Stutter `Wh|-what`: repeat the first Arabic letter, `م|-ماذا`, sparingly. Heavy for Lemon, Brussel Sprout, {name} when moved.
- All-lowercase: Pickle = chat spelling, clipped, no full stops, light dialect flavour. Turnip = small child. An Adult, Granita, Fritter = soft and simple.
- Folksy accents (Beans, Dad, Macaroon, Grits, Shroom, Barley): relaxed spoken Arabic turns, not heavy dialect.
- Queen Drosera: royal plural نحن, grand and doting; calls {name} cute. Plum: official. Blackberry: exact, no chatter.
- `{spirit}` = bug speech being interpreted: slightly formal, curious. Digit strings (Cordia, Letterbugs, Quercus) are gibberish: copy unchanged.
- CAPITALS have no Arabic match: use word choice, `{shake}`/`{size}` already there, or repetition.

## Songs
- Mountain song 11134-11157: timed to music, small syllable counts in NOTES (1-3 words per line). Translate as a whole poem, not line by line.
- Kiwi's lyrics 12239-12258: one line per syllable count (1-20), `{hold}` between syllables. Credits lyrics credits_lyrics_* show only in Japanese.

## Lines and systems that need care
- 7267/7268 = keys: names blocked at name entry; must equal the names used. 4982, 5243, 6697, 7408, 8496 = keys for Curry, Egg, Marzipan, Pancake, Pickle sharing the player's name; 8497 builds "other {0}".
- Clothing names 12582-12722 must all be UNIQUE; Oats' hints 7303-7309 and 8404 name the items. Furniture/clothes inserted by {data temp} have random gender: use neutral rewrites (NOTES "genderhell" give them; some say leave blank).
- Area names (area_name_translate) are inserted in 3964, 10778, 11472: must work after "in"/alone. Directions 4357-4363 likewise.
- 9746 joins three player answers; 10318+ insert painting areas, 10360+ colour names; 12578/12579 "dark {0}/light {0}" (Arabic order: {0} داكن).
- Keep `>` `<` and `#` in 11344-11351, the edge spaces of 1532, 1533, 4637, 4638, 4653 and " or ", parentheses in 12278+, quotes in mail_hint, underscores and `#` in 9771, `\n` in draw_* prompts, keep numbers in Queen/Quercus gibberish.
- 13181-13184 are written in a circle and read both ways. Developer lines (Greg, Em, Lena, Alexis, Madeline) appear under Curry, Egg, Marzipan, Pancake, Shroom: use the developer's gender.
- "Wielder" alone: never shorten to حامل/الحامل (reads "pregnant"); in compounds use الفرشاة (برج الفرشاة).
