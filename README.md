# Chicory: A Colorful Tale — Arabic Translation / تعريب هندباء: حكاية ملونة

<div dir="rtl">

تعريب كامل للعبة **Chicory: A Colorful Tale** على نينتندو سويتش: الحوارات والقوائم والأغراض والملابس واللافتات وشعار
اللعبة، بحروف متصلة ونص من اليمين إلى اليسار، مع صيغ المذكر والمؤنث حسب اختيارك في بداية اللعبة.

**⬇️ [حمّل التعريب من صفحة الإصدارات](../../releases/latest)**

</div>

An unofficial fan Arabic localization of **Chicory: A Colorful Tale** (Nintendo Switch). It replaces the game's **English**
text: about 11,700 lines of dialogue, menus, items, clothes, signs and credits, plus the title logo. Lines addressed to the
player follow the gender picked at the start of the game.

> This project contains **no game files**. The installer builds the mod from your own copy of the game. Not affiliated
> with or endorsed by the game's developers, its publisher or Nintendo.

|           |                                                       |
| --------- | ----------------------------------------------------- |
| Game      | Chicory: A Colorful Tale (`0100DEC01622A000`)         |
| Version   | **1.0.4** (the program patch needs this version)      |
| Language  | Keep the game's language on **English**               |
| Tested on | Eden emulator, Windows                                |

## Install / طريقة التثبيت

1. Download `Chicory-A-Colorful-Tale-Arabic.zip` from [Releases](../../releases/latest) and extract it.
2. Double-click `Chicory-A-Colorful-Tale-Arabic.exe`. It finds Eden, your keys and your game, and installs the mod.
3. Make sure **iTzFaisal-Arabic** is ticked under the game's Properties → Add-Ons, and start the game.

<div dir="rtl">

1. حمّل `Chicory-A-Colorful-Tale-Arabic.zip` من [صفحة الإصدارات](../../releases/latest) وفك ضغطه.
2. شغّل `Chicory-A-Colorful-Tale-Arabic.exe` بنقرة مزدوجة، وسيعثر تلقائيًا على Eden وعلى اللعبة ثم يثبّت التعريب.
3. تأكد أن **iTzFaisal-Arabic** مفعّل في Properties ← Add-Ons، ثم شغّل اللعبة ولغتها على الإنجليزية.

</div>

Full guide and troubleshooting: [INSTALL.md](docs/INSTALL.md)

## Status

- Checked in game: title screen, options, name entry and gender question, the opening up to getting the brush, item popup,
  speech and choice bubbles, text effects, area titles, signs, the phone booth, the post office, the clothing menu, the
  temple inscriptions, the credits.
- **Not yet checked in game:** most of the story after the opening, the map and brush-style tabs of the pause menu, the
  bard's song and the mountain song, the endings.
- Known limits:
  - The language option still says "English".
  - Saves made in English have no gender stored: lines use the feminine until the game asks again.
  - Suggested names appear joined; a name you type yourself in Arabic letters does not.
  - Small words drawn inside pictures (JAM, TO-DO, MUM) and guest artwork stay as they are.
- The translation was machine-assisted. Found a mistake? Open an issue with a screenshot.

## Build from source

Requires [uv](https://docs.astral.sh/uv/), UndertaleModTool CLI and your own RomFS dump of the game **with update 1.0.4** in
`work/rom`.

```sh
uv run tools/build_mod.py                            # -> dist/iTzFaisal-Arabic
uv run --with bsdiff4 --with pycryptodome --with cryptography --with lz4 python tools/make_patches.py   # -> patches/
uv run tools/build_release.py                        # -> dist/Chicory-A-Colorful-Tale-Arabic.zip
```

| What | Where                                                     |
| ---- | --------------------------------------------------------- |
| Text | `text/ar_NN.json` (id → Arabic), rules in `text/GUIDE.md` |
| Logo | `tools/build_logo.py`                                     |

## How it works

- All text lives in `data/text.csv`. The build joins the letters but keeps them in reading order, so the game wraps lines
  correctly.
- The engine draws left to right only. A small program patch (`tools/rtl_hook.c`) turns each finished line right to left,
  keeping numbers, Latin words, button pictures and text effects in place.
- Arabic letters are added to the game's own fonts in `game.win` (`tools/build_fonts.py`).

## License

- Everything in this repository (code and the Arabic translation): [CC BY-NC-SA 4.0](LICENSE)
- Font (`fonts/`): Playpen Sans Arabic, SIL Open Font License 1.1 (license text alongside)

_Chicory: A Colorful Tale_ and its content belong to their owners. This is an unofficial fan project.
