# Önegyensúlyozó e-roller szimulációja SymBRiM-ben

* **`roller_notebook.py`** – az egész munka egyetlen fájlban, mindhárom főfeladattal: paraméterek, modell (`bicycle_def` → `system_def`), szabályozó,
  IDA-s és RK4 szimuláció, ábrák, 3D animáció, az önstabil határok, a növekedési ráta és a vonzási tartomány. A `# %%` sorok cellahatárok.
* **`notebookok/roller_notebook_kormanyzas.ipynb`**, **`notebookok/roller_notebook_hajtas.ipynb`**, **`notebookok/roller_notebook_onstabil.ipynb`** – ugyanez lefuttatva, a kimenetekkel
  (ábrák, 3D animáció; az `onstabil` a stabilitási határok keresése mindkét paraméterkészlettel). A `notebookok/roller_eredmeny_*.html` ugyanezek böngészőben nézhető változata.

## Gyors áttekintés

**Megtekintés futtatás nélkül:** a `notebookok/roller_eredmeny_kormanyzas.html`, `notebookok/roller_eredmeny_hajtas.html` és `notebookok/roller_eredmeny_onstabil.html` fájl a lefuttatott notebook ábrákkal és kiírásokkal; letöltés után (*Download raw file*) böngészőben megnyitható. Az `.ipynb` változatok közvetlenül a GitHubon is megtekinthetők. A kód a `roller_notebook.py` fájlban van; az **1. cella** (Beállítások) elején gyors útmutató mutatja, melyik beállítás melyik dolgozati szakasz eredményét adja.

**Futtatás:**

1. Környezet: Python 3.11 a következő csomagokkal: `symbrim` (a dolgozat a 2025. januári fejlesztői változattal készült), `BicycleParameters` (1.4.0.dev0), `symmeplot` (a 3D animációhoz), `scikits-odes` (Sundials IDA megoldó; a legegyszerűbb conda-val telepíteni), `numpy`, `scipy`, `sympy`, `matplotlib`, `pillow` (a GIF-hez), `jupyter`.
2. A `simulator.py` (a [SymBRiM](https://github.com/mechmotum/symbrim) tutorialjának szimulátora, CC0 licenc, lásd `LICENSE_symbrim_CC0.txt`) a tárolóban van, a notebook mellett.
3. A `data/bicycles/` mappa (a két paraméterkészlet Benchmark-fájljával) legyen a munkamappában.
4. Az 1. cellában a `MODE` (és haladó módban a `VIZSGALAT`) beállítása után az összes cellát le kell futtatni. Néhány példa:

| Beállítás | Eredmény | Dolgozat |
|---|---|---|
| `MODE = "kormanyzas"` / `"hajtas"` | egyensúlyozás nulla sebességnél, ábrák, 3D animáció | 3. fejezet |
| `MODE = "onstabil"` | a szabályozatlan roller önstabil határai, 3D animáció | 4.1 |
| `MODE = "novekedes"`, `VIZSGALAT = "szabalyozott"` | növekedési ráta a sebesség függvényében | 4.2 |
| `MODE = "vonzas"`, `VIZSGALAT = "szabalyozott"` | vonzási tartomány, szabályozott roller | 5.1 |
| `MODE = "vonzas"`, `VIZSGALAT = "szabalyozott_kis"`, `GAINS_VALASZTAS = "erositeskeszlet3"`, `V_LISTA = [0.4]` | egy pont a köztes sebességsávban | 5.3 |

Az 1. cella hat részre tagolódik (feladat, modell, a feladat beállításai, felbontás, megjelenítés, rögzített adatok). A diagramok megjelenítése az `ABRAK`, a PNG-be mentésük az `ABRAK_MENTES`, a 3D animáció a `SHOW_ANIMATION` beállítással kapcsolható. A vonzási tartomány vizsgálata lassú (sebességpontonként több perc), ezért a `V_LISTA` rövid listájával érdemes kezdeni.

**Ami nincs a notebookban.** A dolgozat néhány számítása a zsúfoltság elkerülése végett külön készült (a paraméterek átszámítása, a vonzási határ keresése nulla sebességnél, az ábrák összeállítása Horváth ábráival, a nyomatékcsúcsok és lecsengési idők, az erősítéskeresés; lásd a dolgozat 3.3.1 szakaszának „Külön számítások” bekezdését). Ezek ugyanarra az alapra épülnek, és a kirajzolt pontok a notebook szimulációival visszaellenőrizhetők: a notebook a SymBRiM működtetéséhez szükséges szimulációs kódot adja, amellyel a dolgozatban tárgyalt minden rész egyes esetekre megjeleníthető.

## Használat

**Notebookba másolva:** új notebookban, `symbrim-dev` kernellel, a fájl cellánként bemásolható (minden `# %%` új cella).  
**VS Code-ban:** a megnyitott `.py` cellái a fölöttük lévő *Run Cell* gombbal vagy Shift+Enterrel futtathatók (Interactive Window).  
**Scriptként:** `python roller_notebook.py`.

Az **1. cellában** van minden beállítás, hat részre tagolva: (1) a feladat (`MODE`, `VIZSGALAT`), (2) a modell (`PARAM_SET`, `GAINS_VALASZTAS`, `SEBESSEG`), (3) a feladat beállításai (pl. `PHI_DOT0`, `V_FWD`, `V_LISTA`), (4) a számítás felbontása (`SOLVER`, `H_STEP`, `T_END`, `T_VONZAS`, …), (5) a megjelenítés (`ABRAK`: diagramok megjelenítése ki/be, `ABRAK_MENTES`: mentésük PNG-be ki/be, `SHOW_ANIMATION`: 3D animáció ki/be), (6) rögzített adatok (Horváth erősítései). A cella elején gyors útmutató mutatja, melyik beállítás-kombináció melyik dolgozati szakasz eredményét adja. Egy futtatáshoz általában a `MODE` (és a `VIZSGALAT`) átírása elég:

| `MODE` | főfeladat | mit csinál | dokumentáció |
|---|---|---|---|
| `"kormanyzas"`, `"hajtas"` | 1. | egyensúlyozás nulla sebességnél (Horváth szabályozói), ábrák, 3D animáció | 3. fejezet |
| `"onstabil"` | 2. | a szabályozatlan roller önstabil sebességtartományának két határa (13. cella), haladó roller animációja követő kamerával | 4.1 |
| `"novekedes"` | 2. | a szabályozott roller növekedési rátája σ a sebesség függvényében; kis sebességnél a stabilitási határok (14. cella) | 4.2, 5.3 |
| `"vonzas"` | 3. | a vonzási tartomány: a kritikus kezdeti dőlési sebesség φ̇₀*(v) szabályozottan és szabályozatlanul (15. cella) | 5.1–5.3 |

A 8–11. cella (bemutató szimuláció, ábrák, animáció) csak a `kormanyzas`, `hajtas` és `onstabil` módban fut; a 12–15. cella a haladó roller közös eszközeit és vizsgálatait tartalmazza. A 16. cella (`MODE = "kormanyzas"`) a dokumentáció 3.5.1 szakaszának összevetése: a zárt hurkú sajátértékek τ = 0-nál, rögzített első kerékkel (a 4. cella `rendszer_epit("rogzitett")` ága), Horváth B.4 mátrixaiból számolt gyökökkel együtt.

**A megoldó** is itt választható: `SOLVER = "ida"` (Sundials DAE-megoldó, alapértelmezett), `"rk4"` vagy `"euler"` (Horváth módszere; fix lépésköz).
RK4/Euler esetén a lépésközt a `H_STEP` adja (`None` = automatikus: RK4 5·10⁻⁴ s kormányzásnál, 2,5·10⁻⁴ s hajtásnál; Euler 5·10⁻⁵ s),
a késleltetés múltját a `PAST` (`"nulla"`: nulla múlt, mint Horváthnál; `"folytonos"`: a kezdeti állapot folytatása, az IDA mindig ezt használja).
Ellenőrzött értékek (kormányzás, 5 s): IDA 0,228 rad; RK4 nulla múlttal 0,244 rad, folytonos múlttal 0,228 rad; Euler (h = 5·10⁻⁵ s) 0,245 rad a kormányszög csúcsa.

## Szabályozatlan roller előre haladva (`MODE = "onstabil"`, AVEC 2026 cikk Fig. 3)

(Az `onstabil` az „önstabil” szó ékezet nélkül, mint a `kormanyzas` és a `hajtas`.) A szabályozatlan roller egyenes menete a cikk szerint
(4,0; 5,7) m/s között önstabil. A 13. cella a két határt **időszimulációval** keresi: adott sebességnél kis zavarás után a dőlés-kormányzás
állapot amplitúdójának burkolóját két egymás utáni időablakban veti össze (növekedési ráta σ; σ < 0 lecseng, σ > 0 nő), először durva
sebességpásztázással, majd bisekcióval, és a végén kiírja a két határt. A 11. cella a haladó rollert **követő kamerával** animálja
(a kamera a roller körül marad, a talajrács elcsúszik alatta; a felirat az időt, a sebességet és a dőlést mutatja). Beállítások az 1. cellában:

* `PARAM_SET`: `"parameterkeszlet2"` (a cikk 1. táblázata: a kerekek tengely körüli tehetetlensége a NAGYOBB, `Parameterkeszlet2`), `"parameterkeszlet1"` (az eredeti PhD-érték:
  a tengely körüli a KISEBB, `Parameterkeszlet1`), `"mindketto"` (egymás után mindkettő), `"auto"` (kormányzás/hajtás: `"parameterkeszlet1"`, onstabil: `"parameterkeszlet2"`).
* `V_FWD`, `T_DEMO`, `ZAVARAS_ONSTABIL`, `ANIM_T_ONSTABIL`, `ANIM_GYORSITAS`: a bemutató sebessége (4,8 m/s, mint a cikk Fig. 4-e), hossza, a kezdeti dőlési
  sebessége (0,15 rad/s) és az animáció hossza. Instabil sebességnél (pl. `V_FWD = 3.0`) a roller kidől (`onstabil_3d_v3.0_kidol.gif`). Az 5,7 m/s fölötti capsize-kidőlés lassú, ezért pl. `V_FWD = 8.0`, `T_DEMO = 45.0`, `ANIM_T_ONSTABIL = 45.0`, `ANIM_GYORSITAS = 4.0` (a lejátszás 4×-es; `onstabil_3d_v8.0_capsize.gif`).
* `HATAR_KERESES = False` kikapcsolja a határkeresést (csak a bemutató szimuláció és az animáció fut); `V_MAX`: a pásztázás felső határa.

A roller sebességét a **hátsó kerék szögsebessége** adja (Moore-konvenció: előre gördüléskor −v/R), mint Horváth és Bachrathy (2026) cikkében; `SEBESSEG = "allando"` esetén ez kinematikai kényszer (a 4. cella `rendszer_epit` függvénye), így a sebesség állandó.

Eredmény (előre haladási sebesség, m/s, időszimulációból; mindkét sebességmodellben ugyanaz):

| paraméterkészlet | instabil → stabil (weave) | stabil → instabil (capsize) |
|---|---|---|
| a cikk (Fig. 3) | ≈ 4,0 | ≈ 5,7 |
| `parameterkeszlet2` (a cikk értékei) | 4,015 | 5,680 |
| `parameterkeszlet1` (eredeti PhD-értékek) | 5,425 | 7,608 |

Kimenetek (az `eredmenyek/` mappában): `onstabil_hatarok.png` (a növekedési ráta a sebesség függvényében), `onstabil_3d.gif` (4,8 m/s, követő kamera), `onstabil_3d_v3.0_kidol.gif`, `onstabil_3d_v8.0_capsize.gif`.
Megjegyzés: 4,8 m/s-nál a szabályozatlan roller kb. 0,25 rad/s kezdeti dőlési sebességig áll vissza, 0,3 rad/s-nál már kidől (a vonzási tartomány kicsi).

## Növekedési ráta és vonzási tartomány (`MODE = "novekedes"` és `"vonzas"`)

Beállítások az 1. cellában: `VIZSGALAT` (melyik vizsgálat), `V_LISTA` (a sebességek; `None` = alapértelmezett lista), `GAINS_VALASZTAS` (`"erositeskeszlet1"`: Horváth nulla sebességű erősítései, `"erositeskeszlet2"`: Horváth és Bachrathy 2026 Table 2 erősítései, `"erositeskeszlet3"`: erősítéskereséssel talált készlet a 0,3–0,575 m/s sávra), `SEBESSEG` (a haladó roller sebességének modellje: `"allando"` = a cikk modellje, a hátsó kerék szögsebessége kinematikai kényszer, alapértelmezett; `"szabad"` = szabadon gördülő roller, a sebességet csak a hátsó kerék kezdeti szögsebessége adja, összehasonlításra), `T_VONZAS` (a futás hossza), `H_VONZAS` (a lépésköz), `FELEZES_LEPES` (a bisekció lépésszáma).

| `MODE` | `VIZSGALAT` | mit számol | dokumentáció | kb. idő |
|---|---|---|---|---|
| `novekedes` | `szabalyozott` | a szabályozott roller σ(v), 0,25–15 m/s, az Erősítéskészlet 2-vel, τ = 10 ms | 4.2 | 15 s / pont |
| `novekedes` | `szabalyozott_kis` | ugyanez 0–0,6 m/s között (Erősítéskészlet 1-gyel: `GAINS_VALASZTAS = "erositeskeszlet1"`, 0–0,05 m/s) | 5.3 | 15 s / pont |
| `vonzas` | `szabalyozott` | φ̇₀*(v), Erősítéskészlet 2; a sebesség modellje a `SEBESSEG` szerint | 5.1 | 5–10 perc / pont |
| `vonzas` | `szabalyozott_kis` | ugyanez kis sebességnél (0,6–1 m/s; Erősítéskészlet 1-gyel 0–0,045 m/s) | 5.2 | 3–25 perc / pont |
| `vonzas` | `szabalyozatlan` | a szabályozatlan roller φ̇₀*(v) az önstabil tartományban (finom pontok: `T_VONZAS = 100`) | 5.1, 5.3 | 3–10 perc / pont |

A vonzásnál az alapértelmezett sebességlista rövid (egy–két pont); a dokumentáció táblázatainak teljes listáját a `V_LISTA`-val adható meg. Ellenőrzött értékek (a cikk paramétereivel): σ(0,6 m/s) = −0,21, σ(1 m/s) = −3,08 1/s; φ̇₀*(1 m/s) = 2,089, φ̇₀*(4,8 m/s) = 7,671 rad/s (`SEBESSEG = "allando"`, a cikk modellje), 2,171 és 8,449 rad/s (`"szabad"`); a szabályozatlan roller 4,8 m/s-nál 0,278 rad/s. A határ a lépésközzel elsőrendűen változik (a késleltetés nulla múltja miatt): a szabályozott 4,5 m/s-os határ h = 1; 0,5; 0,25 ms-nál 7,2841; 7,2769; 7,2736 rad/s. Minden szimulációnál a kiírás megadja a leállás okát (RK4: `|dőlés| > 1,45 rad`, ez saját választású küszöb; vagy `végigfutott a végidőig`).

## Amire szükség van

* a `simulator.py` (a SymBRiM tutorialjából, CC0 licenc) – a tárolóban van, a notebook mellett;
* a `data/bicycles/Parameterkeszlet1/…` (PhD-értékek) és `data/bicycles/Parameterkeszlet2/…` (a cikk értékei) paraméterfájl a munkamappában
  (`Path.cwd()/"data"`); a 3. cella csak beolvassa őket (a mappa a repóban megvan; az átváltás szabályait a dokumentáció 3.2.4 szakasza írja le). A fájlnév egy szó + `Benchmark` legyen (a BicycleParameters
  névkonvenciója: a `ParameterKeszlet2` nem működik, mert nagybetűknél szavakra bontja a nevet).

## További fájlok

* A `*.png`, `*.gif` és `*.npz` fájlok (ábrák, 3D animáció, mentett adatok) a futtatáskor az `eredmenyek/` mappába kerülnek; törölhetők, újra létrejönnek.
* A cellák a diplomamunka szakaszaira hivatkoznak: `[Dok. 3.3.2]` stb.
