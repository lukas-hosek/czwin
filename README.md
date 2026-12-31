# CZ - Wintermute keyboard layout for Linux

Moje vlastní rozložení klávesnice. Všechny závorky, podtřžítka, otazníky atd jsou tam, kde jsou na
klasické anglické klávesnici, ale horní řádka píše české znaky. Klávesa `=` píše rovnítko jako anglická,
ale pokud hned po ní napíšete znak, ke kterému se dá přidat čárka, tak ji tam přidá, tak jak to dělá
česká QWERTY:

- `=`, `Space` = `= `
- `=`, `a` = `á`

Stejně tak `Shift` + `=` píše plus, jako anglická, ale pokud hned poté napíšete písmenko, ke kterému se
dá přidat háček, tak ho tam přidá, jako česká QWERTY:

- `Shift` + `=`, `Space` = `+ `
- `Shift` + `=`, `e` = `ě`

Plus pár dalších vychytávek.


- **Číselné klávesy:** `1 ě š č ř ž ý á í é`; se Shiftem anglické symboly
- **`ú`, `–`, `ů`** jsou na amerických klávesách `[`, `]` a `;`. `[` a `]` s `AltGr` píší hranaté závorky.
- **`;` a `~`** jsou na klávese vlevo od `1`. S `AltGr` píše `°`, s `AltGr` + `Shift` zpětný apostrof.
- **`=` následováno samohláskou** dává á é í ó ú ý. **`+` následováno písmenem** dává ě š č ř ž ď ť ň ů.
  Všechny ostatní klávesy napíšou `=` nebo `+` a pak fungují jako obvykle.
- **AltGr + písmeno** dává řecká písmena.
- **Caps Lock** dává velká česká písmena (běžné na Linuxu, jiné než na Windows).

## Instalace

    ./build.sh
    sudo apt install ./dist/czwin-layout_1.0_all.deb

Odhlaste se, znovu se přihlaste, a pak přidejte:
**Keyboard > Layouts**, přidat **Czech (CZ - Wintermute)**, verze IBus

V balíku je ještě XKB verze **CZ - Wintermute (basic, without IBus)**, ale tam se klávesa `=` nechová správně -
dají se psát háčky a čárky, ale ne rovnítko.

## Odinstalace

Odstraňte layout v nastavení **Keyboard > Layouts**, a potom:

    sudo apt remove czwin-layout

## Licence

MIT, viz [LICENSE](LICENSE).

## Testy

    for t in tests/test_*.py; do python3 "$t"; done
