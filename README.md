# Simulace výrobní linky rámů jízdních kol

Semestrální práce z předmětu **Objektově orientované programování** (téma *Robotická linka – řízení výrobního procesu*).

Program simuluje robotickou výrobní linku, na které se vyrábějí rámy jízdních kol. Každý rám postupně prochází čtyřmi stanicemi: **řezání → svařování → lakování → kontrola**. Simulace běží v diskrétních časových krocích, svářecí robot se občas porouchá a kontrola část rámů vyřadí jako zmetky. Na konci program vypíše log celého procesu a statistiky výkonu linky, včetně úzkého hrdla (stanice, která linku nejvíce zdržuje).

---

## Obsah

1. [Splnění zadání](#splnění-zadání)
2. [Struktura projektu](#struktura-projektu)
3. [Požadavky](#požadavky)
4. [Instalace](#instalace)
5. [Spuštění programu](#spuštění-programu)
6. [Spuštění testů](#spuštění-testů)
7. [Ukázka výstupu](#ukázka-výstupu)
8. [Jak simulace funguje](#jak-simulace-funguje)
9. [Možné problémy a jejich řešení](#možné-problémy-a-jejich-řešení)
10. [Autor](#autor)

---

## Splnění zadání

| Požadavek zadání | Kde je v kódu |
|---|---|
| Díly putují po lince ve frontě | třída `Part`, fronta `_queue` u každého robota |
| Robot má omezený čas cyklu a zpracuje jen určitý typ dílu | atributy `cycle_time` a `accepts`, kontrola v `add_to_queue()` |
| Robot má frontu úloh a stav (pracuje / čeká / porucha) | atribut `state` s hodnotami `working` / `waiting` / `broken` |
| Simulace v diskrétních časových krocích | `ProductionLine.step()` a `Robot.tick(dt)` |
| **Abstrakce** – základní třída `Robot` s `process(part)` a `tick(dt)` | `Robot(ABC)` s abstraktní metodou `process()` |
| **Dědičnost** – specializované roboty | `Cutter`, `Welder`, `Painter`, `Inspector` |
| **Kompozice** – `ProductionLine` obsahuje roboty a díly | `ProductionLine.robots` a `ProductionLine.parts` |
| **Výstup** – log procesu (čas, robot, díl) | seznam `ProductionLine.log` |
| **Výstup** – statistiky (vyrobené díly, prostoje, úspěšnost kontroly) | `ProductionLine.print_statistics()` |
| Základní testy | soubor `test_factory.py` |

---

## Struktura projektu

```
bike-frame-line/
├── factory.py        # všechny třídy simulace
├── main.py           # spouštěcí soubor – vytvoří linku, spustí simulaci, vypíše výsledky
├── test_factory.py   # základní testy
├── README.md         # tento soubor
└── .gitignore        # soubory, které Git ignoruje (__pycache__)
```

**Třídy v `factory.py`:**

| Třída | Popis |
|---|---|
| `Part` | jeden rám jízdního kola, pamatuje si své číslo a stav (`raw`, `cut`, `welded`, `painted`, `approved`, `rejected`) |
| `Robot` | abstraktní základní třída všech stanic – fronta, stav, odpočet času, poruchy |
| `Cutter` | řezání trubek (2 časové kroky, přijímá `raw`) |
| `Welder` | svařování (3 časové kroky, přijímá `cut`), po každém 5. rámu se porouchá na 3 kroky |
| `Painter` | lakování (4 časové kroky, přijímá `welded`), nejpomalejší stanice |
| `Inspector` | kontrola (2 časové kroky, přijímá `painted`), každý 6. rám vyřadí jako zmetek |
| `ProductionLine` | celá linka – obsahuje roboty a rámy, posouvá rámy mezi stanicemi, vede log a statistiky |

**Vztahy mezi třídami:**

```
Robot (abstraktní třída)            ProductionLine
 ├── Cutter                          ├── robots: [Cutter, Welder, Painter, Inspector]   (kompozice)
 ├── Welder                          └── parts:  [Part, Part, ...]                       (kompozice)
 ├── Painter
 └── Inspector          (dědičnost)
```

---

## Požadavky

- **Python 3.6 nebo novější** (program používá f-stringy, které starší verze neznají).
  Otestováno na Pythonu 3.10 a 3.14.
- **Žádné další knihovny** – program používá pouze standardní knihovnu Pythonu, není potřeba nic instalovat přes `pip`.
- **Operační systém:** projekt byl vytvořen na macOS, ale kód neobsahuje nic specifického pro konkrétní systém, takže funguje stejně na **macOS, Windows i Linuxu**. Liší se jen příkaz, kterým se spouští Python (viz níže).
- **Git** je volitelný – projekt lze stáhnout i jako ZIP.

---

## Instalace

### 1. Zkontrolujte, zda máte Python

Otevřete terminál (macOS: aplikace *Terminál*, Windows: *Příkazový řádek* nebo *PowerShell*, Linux: terminál) a zadejte:

| Systém | Příkaz |
|---|---|
| macOS / Linux | `python3 --version` |
| Windows | `python --version` nebo `py --version` |

Pokud se vypíše např. `Python 3.12.1`, je vše v pořádku (verze musí být alespoň 3.6).

### 2. Pokud Python chybí, nainstalujte ho

- Stáhněte instalátor z [python.org/downloads](https://www.python.org/downloads/).
- **Windows:** v prvním okně instalátoru **zaškrtněte „Add python.exe to PATH“**. Bez toho nebude příkaz `python` v terminálu fungovat.
- Po instalaci zavřete a znovu otevřete terminál a zopakujte krok 1.

### 3. Stáhněte projekt

**Možnost A – přes Git:**

```
git clone https://github.com/larioart/bike-frame-line.git
cd bike-frame-line
```

**Možnost B – bez Gitu (ZIP):**

1. Otevřete [github.com/larioart/bike-frame-line](https://github.com/larioart/bike-frame-line).
2. Klikněte na zelené tlačítko **Code → Download ZIP**.
3. ZIP rozbalte. Vznikne složka `bike-frame-line-main`.
   Na Windows funkce „Extrahovat vše“ někdy vytvoří složku ve složce (`bike-frame-line-main\bike-frame-line-main`). Správná je ta, ve které je přímo soubor `main.py`.
4. V terminálu se do ní přesuňte, např.:
   - macOS / Linux: `cd ~/Downloads/bike-frame-line-main`
   - Windows (PowerShell): `cd ~\Downloads\bike-frame-line-main`
   - Windows (Příkazový řádek): `cd %USERPROFILE%\Downloads\bike-frame-line-main`

> **Důležité:** všechny další příkazy spouštějte **uvnitř složky projektu** (tam, kde je soubor `main.py`).

---

## Spuštění programu

| Systém | Příkaz |
|---|---|
| macOS / Linux | `python3 main.py` |
| Windows | `python main.py` nebo `py main.py` |

Program nevyžaduje žádný vstup od uživatele. Simulace proběhne sama a výsledek se vypíše do terminálu.

Počet rámů lze změnit v souboru `main.py` na řádku `line = ProductionLine(10)`, např. na `ProductionLine(20)`.

---

## Spuštění testů

| Systém | Příkaz |
|---|---|
| macOS / Linux | `python3 test_factory.py` |
| Windows | `python test_factory.py` nebo `py test_factory.py` |

Pokud vše funguje, vypíše se:

```
All tests passed
```

Pokud některý test selže, program skončí chybou `AssertionError` a ukáže řádek, na kterém test selhal.

**Co testy ověřují:**

1. Nový rám začíná ve stavu `raw`.
2. Robot odmítne díl ve špatném stavu (`Welder` nepřijme surový rám → `ValueError`).
3. `Cutter` po 2 časových krocích vrátí rám ve stavu `cut`.
4. `Welder` se po 5. rámu porouchá.
5. Celá linka s 10 rámy skončí v čase 44 s 9 schválenými a 1 vyřazeným rámem.

Testy jsou napsané jako obyčejné funkce s `assert`, takže je lze spustit i nástrojem `pytest`, pokud ho máte nainstalovaný (`pytest test_factory.py`). Není to ale nutné.

---

## Ukázka výstupu

Výstup pro 10 rámů (zkráceno):

```
t=2: Cutter finished Frame 1 (cut)
t=4: Cutter finished Frame 2 (cut)
t=4: Welder finished Frame 1 (welded)
t=6: Cutter finished Frame 3 (cut)
t=7: Welder finished Frame 2 (welded)
t=7: Painter finished Frame 1 (painted)
t=8: Cutter finished Frame 4 (cut)
t=8: Inspector finished Frame 1 (approved)
...
t=16: Welder finished Frame 5 (welded)
t=16: Welder broke down
...
t=19: Welder repaired
...
t=44: Inspector finished Frame 10 (approved)
All frames finished at time 44
--- Statistics ---
Total time: 44
Frames produced: 9, rejected: 1
Inspection success rate: 90.0 %
Cutter: finished 10, downtime 0, longest queue 9, busy 45 %
Welder: finished 10, downtime 6, longest queue 4, busy 68 %
Painter: finished 10, downtime 0, longest queue 2, busy 91 %
Inspector: finished 10, downtime 0, longest queue 0, busy 45 %
Bottleneck: Painter
```

Simulace je deterministická (bez náhody), takže při každém spuštění dostanete přesně stejný výsledek.

---

## Jak simulace funguje

1. `ProductionLine` vytvoří 4 roboty v pořadí výroby a zadaný počet rámů. Všechny rámy čekají ve frontě před prvním robotem (`Cutter`).
2. V každém časovém kroku (`step`) dostane každý robot jeden `tick`:
   - **čeká** (`waiting`) – pokud má ve frontě rám, vezme ho a začne pracovat,
   - **pracuje** (`working`) – odpočítává čas cyklu; po jeho uplynutí zavolá `process()` a vrátí hotový rám,
   - **porucha** (`broken`) – nic nevyrábí, jen odpočítává opravu a počítá prostoje.
3. Hotový rám linka předá do fronty dalšího robota. Poslední robot (`Inspector`) už nikomu nepředává.
4. Simulace končí, když je každý rám buď `approved`, nebo `rejected`.

**Význam statistik:**

| Statistika | Význam |
|---|---|
| Total time | počet časových kroků celé simulace |
| Frames produced / rejected | počet schválených a vyřazených rámů |
| Inspection success rate | podíl schválených rámů v % |
| finished | kolik rámů daný robot zpracoval |
| downtime | kolik kroků byl robot v poruše |
| longest queue | nejdelší fronta, která se před robotem vytvořila |
| busy | kolik % celkového času robot skutečně pracoval |
| Bottleneck | robot s nejvyšším vytížením – ten omezuje výkon celé linky |

---

## Možné problémy a jejich řešení

| Problém | Příčina | Řešení |
|---|---|---|
| `python3: command not found` / `'python3' is not recognized` (Windows) | na Windows se Python spouští jinak | použijte `python` nebo `py` |
| Po zadání `python` se na Windows otevře Microsoft Store | Python není nainstalovaný nebo není v PATH | nainstalujte Python z python.org a zaškrtněte „Add python.exe to PATH“ |
| `python: command not found` (macOS / Linux) | na macOS a Linuxu se používá `python3` | použijte `python3` |
| `can't open file 'main.py': No such file or directory` | terminál není ve složce projektu | přesuňte se do složky příkazem `cd` (viz Instalace, krok 3) |
| `ModuleNotFoundError: No module named 'factory'` | soubor se spouští z jiné složky, nebo chybí `factory.py` | spouštějte příkazy ve složce projektu, kde jsou všechny `.py` soubory |
| `SyntaxError` u řádků s `f"..."` | příliš stará verze Pythonu (nižší než 3.6) | nainstalujte novější Python |
| macOS po zadání `git` nabídne instalaci „Command Line Developer Tools“ | Git není nainstalovaný | potvrďte instalaci, nebo stáhněte projekt jako ZIP |
| Ve složce se objeví `__pycache__` | Python si ukládá zkompilované soubory | je to normální, složku lze smazat a Git ji ignoruje |

---

## Autor

**Artem Larionov**
Semestrální práce z předmětu Objektově orientované programování, zimní semestr 2026/2027.
