# iTzFaisal-Arabic — تعريب هندباء: حكاية ملونة

## العربية

<div dir="rtl">

تعريب للعبة **Chicory: A Colorful Tale** (نينتندو سويتش) على محاكي **Eden**. يحل التعريب محل اللغة الإنجليزية: الحوارات
والقوائم والأغراض والملابس واللافتات وشعار اللعبة.

### المتطلبات

- اللعبة مضافة إلى Eden وتعمل، **بإصدار 1.0.4** (اللعبة الأساسية مع التحديث).
- مفاتيح جهازك (`prod.keys`) مثبتة في Eden كالمعتاد.
- ويندوز 10 أو 11.

### التثبيت

1. حمّل `Chicory-A-Colorful-Tale-Arabic.zip` وفك الضغط.
2. شغّل `Chicory-A-Colorful-Tale-Arabic.exe` بنقرة مزدوجة. سيعثر البرنامج تلقائيًا على Eden وعلى اللعبة، ثم يبني ملفات
   التعريب من نسختك ويثبّتها.
3. في Eden: انقر بزر الفأرة الأيمن على اللعبة ← Properties ← Add-Ons، وتأكد أن **iTzFaisal-Arabic** مفعّل.
4. شغّل اللعبة ولغة المحاكي على **الإنجليزية (English)**، واترك لغة اللعبة على English.

إذا لم يعثر البرنامج على اللعبة، ضع ملفي NSP للعبة والتحديث بجانب البرنامج وشغّله مرة أخرى، أو اسحب الملفات وأفلتها فوقه.

### ملاحظات

- يُفضّل بدء لعبة جديدة: ستسألك اللعبة عن صيغة المخاطبة (مذكر أو مؤنث). الحفظ القديم بالإنجليزية يستخدم صيغة المؤنث إلى
  أن تسألك اللعبة مجددًا.
- الأسماء المقترحة تظهر بحروف متصلة، أما الاسم الذي تكتبه بنفسك بحروف عربية فتظهر حروفه منفصلة.

### إلغاء التثبيت

ألغِ تفعيل **iTzFaisal-Arabic** من Add-Ons، أو احذف المجلد
`%APPDATA%\eden\load\0100DEC01622A000\iTzFaisal-Arabic`.

</div>

---

## English

Arabic translation of **Chicory: A Colorful Tale** (Nintendo Switch) for the **Eden** emulator. It replaces English:
dialogue, menus, items, clothes, signs and the title logo.

### Requirements

- The game added to Eden and working, at **version 1.0.4** (base game + update).
- Your console keys (`prod.keys`) set up in Eden as usual.
- Windows 10 or 11.

### Install

1. Download `Chicory-A-Colorful-Tale-Arabic.zip` and extract it.
2. Double-click `Chicory-A-Colorful-Tale-Arabic.exe`. It finds Eden and your game, builds the Arabic files from your own
   copy and installs them.
3. In Eden: right-click the game → Properties → Add-Ons → make sure **iTzFaisal-Arabic** is checked.
4. Start the game with the emulator's language set to **English**, and leave the game's own language on English.

If the game isn't found, put the base and update NSPs next to the program, or drag them onto it, and run it again.

### Notes

- A new game is best: it asks how to address you (masculine or feminine). An older English save uses the feminine until the
  game asks again.
- Suggested names appear joined; a name you type yourself in Arabic letters appears unjoined.

### Where it looks

- Eden's user folder: `%APPDATA%\eden`, or a portable `user` folder next to the program. Other yuzu-family emulators
  (Citron, Sudachi, Suyu, Torzu, yuzu) are also detected.
- Your game: Eden's game folders (NSP and XCI), games installed into Eden's NAND, and files next to the program.

### Uninstall

Untick **iTzFaisal-Arabic** under Add-Ons, or delete `%APPDATA%\eden\load\0100DEC01622A000\iTzFaisal-Arabic`.

### Troubleshooting

| Problem                         | Fix                                                                                                        |
| ------------------------------- | ---------------------------------------------------------------------------------------------------------- |
| Update 1.0.4 was not found      | Install the 1.0.4 update in Eden (File → Install Files to NAND), or put the update NSP next to the program |
| The game was not found          | Add the game folder in Eden, or put the NSP / XCI next to the program                                      |
| Eden was not found              | Start Eden once with your keys installed, or pass `--emu-dir`                                              |
| `prod.keys` was not found       | Install your keys in Eden, or pass `--keys`                                                                |
| No working title key            | Your keys are older than the game; dump newer keys from your console                                       |
| A file is not from v1.0.4       | `--romfs` was given a different version's dump, or a file in it was changed                                |
| Letters run left to right       | The program patch is not active: check that the game is at 1.0.4 and the mod is ticked                     |

Advanced options: `Chicory-A-Colorful-Tale-Arabic.exe --help` (`--romfs` for a RomFS you dumped yourself, `--out` for
another output folder). Linux / macOS: run the script from the source code: `uv run installer/install.py`.
