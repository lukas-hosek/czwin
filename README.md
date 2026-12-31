# CZ - Wintermute keyboard layout for Linux

Moje vlastní rozložení klávesnice. Všechny závorky, podtřžítka, otazníky atd jsou tam, kde jsou na
klasické anglické klávesnici, ale horní řádka píše české znaky. Klávesa `=` píše rovnítko jako anglická,
ale pokud hned po ní napíšete znak, ke kterému se dá přidat čárka, tak ji tam přidá, tak jak to dělá
česká QWERTY:

- `=`, `Space` = `= `
- `=`, `a` = `á`

Stejně tak `Shift` + `=` píše plus, jako anglická, ale pokud hned poté napíšete písmenku, ke kterému se
dá přidat háček, tak ho tam přidá, jako česká qwerty:

- `Shift` + `=`, `Space` = `+ `
- `Shift` + `=`, `e` = `ě`

Plus pár dalších vychytávek.


- **Číslickové klávesy:** `1 ě š č ř ž ý á í é`; s Shoftem anglické symboly
- **`ú`, `–`, `ů`** jsou na americkách klávesách `[`, `]` a `;`. `[` a `]` s `AltGr` píší hranaté závorky.
- **`;` and `~`** are on the key left of `1`. AltGr adds `°`, AltGr+Shift adds a backtick.
- **`=` následováno samohláskou** dává á é í ó ú ý. **`+` následováno písmenem dává** gives ě š č ř ž ď ť ň ů.
  Všechny ostatní klávesy dávají `=` or `+` a následně jako obvykle.
- **AltGr + letter** dává řecká písmena.
- **Caps Lock** dává velká česká písmena (běžné na Linuxu, jiné než na WIndows).

## Instalace

    ./build.sh
    sudo apt install ./dist/czwin-layout_1.1_all.deb

Odhlašte se, znovu se přihlašte, a pak přidejte:
**Keyboard > Layouts**, přidat **Czech (CZ - Wintermute)**, verze IBus

V balíku je ještě XKb verze **CZ - Wintermute (basic, without IBus)**, ale tam se klávesa `=` nechová správně -
dají se psát háčky a čárky, ale ne rovnítko.

## Odinstalace

Odstraňte layour v nastavení **Keyboard > Layouts**, a potom:

    sudo apt remove czwin-layout

## Testy

    for t in tests/test_*.py; do python3 "$t"; done
