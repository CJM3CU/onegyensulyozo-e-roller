# %% [markdown]
# # Önegyensúlyozó e-roller – symbrim szimuláció (Horváth (2025) PhD, 3. fejezet)
#
# **Egyetlen, önálló fájl.** Két módon használhatod:
# * **Notebookba:** másold be cellánként (a `# %%` sorok a cellahatárok), vagy VS Code-ban
#   *Interactive Window*-ban futtasd (Shift+Enter cellánként).
# * **Scriptként:** `python roller_notebook.py` (a WSL-ben, `symbrim-dev` környezetben).
#
# Egyensúlyozás két módon (Horváth): `"kormanyzas"` – a kormány nyomatékával, `"hajtas"` – az első kerék
# hajtásával (a kormány δ = π/2-nél rögzítve). Válaszd ki az 1. cellában.
#
# Harmadik üzemmód: `"onstabil"` (az "önstabil" ékezet nélkül) – a szabályozatlan roller előre haladva (AVEC 2026 cikk,
# Fig. 3): az önstabil sebességtartomány két határa (instabil → stabil ≈ 4,0 m/s és stabil → instabil ≈ 5,7 m/s)
# időszimulációval (bisekcióval) keresve, és a haladó roller 3D animációja követő kamerával. A paraméterkészlet
# (`PARAM_SET`) választható: a cikk értékei (`"parameterkeszlet2"`) vagy az eredeti PhD-értékek (`"parameterkeszlet1"`, a kerekek
# tehetetlensége felcserélve), vagy mindkettő egymás után (`"mindketto"`).
#
# A modell felépítése a SymBRiM négylépéses munkafolyamatát követi (`bicycle_def` → `system_def` →
# `Simulator` → megoldó: IDA vagy fix lépésközű RK4 / explicit Euler, az 1. cellában választható).
# Minden cella a dokumentáció egy szakaszára hivatkozik: [Dok. x.y]
# (3. fejezet: az első főfeladat, a kód működése a 3.3 szakaszban; 4. fejezet: a második főfeladat; 5. fejezet: a harmadik főfeladat).
#
# Előfeltétel: a `simulator.py` (a symbrim tutorial szimulátora) elérhető legyen: a fájl megkeresi a munkamappában,
# a home-könyvtárban vagy a `~/dev/symbrim/docs/tutorials` alatt.

# %% [Dok. 3.3.1] 1. Beállítások – itt módosíts
# ======================================================================================================================
# Futtatáshoz csak ebben a cellában kell átírni valamit, utána az összes cella futtatható (Run All).
#
#  1. lépés: a feladat kiválasztása (MODE, és a haladó módoknál a VIZSGALAT)
#  2. lépés: a modell: paraméterkészlet, erősítéskészlet, sebességmodell
#  3. lépés: a feladat beállításai (csak a kiválasztott mód használja őket)
#  4. lépés: a számítás felbontása: megoldó, lépésköz, időtartam
#  5. lépés: a megjelenítés: diagramok, 3D animáció
#  6. rész:  rögzített adatok (Horváth erősítései); reprodukáláshoz ne módosítsd
#
# Gyors útmutató (a nem említett beállítások az alapértéken maradnak):
#   MODE = "kormanyzas" | "hajtas"                      egyensúlyozás nulla sebességnél, ábrák és 3D animáció      [Dok. 3. fejezet]
#   MODE = "onstabil"                                   a szabályozatlan roller önstabil határai, 3D animáció      [Dok. 4.1]
#   MODE = "novekedes", VIZSGALAT = "szabalyozott"      növekedési ráta a sebesség függvényében                    [Dok. 4.2, 5.3]
#   MODE = "vonzas",    VIZSGALAT = "szabalyozott"      a vonzási tartomány határa, szabályozott roller            [Dok. 5.1]
#   MODE = "vonzas",    VIZSGALAT = "szabalyozatlan"    ugyanez szabályozatlan rollerre                            [Dok. 5.1–5.2]
#   MODE = "vonzas",    VIZSGALAT = "szabalyozott_kis", GAINS_VALASZTAS = "erositeskeszlet3", V_LISTA = [0.4]    kis sebesség  [Dok. 5.3]
#
# Melyik cella fut le melyik módban:
#   2–7. cella (importok, modell, paraméterek, szabályozó)  minden módban
#   8–11. cella (szimuláció, ábrák, 3D animáció)             "kormanyzas", "hajtas", "onstabil"
#   12. cella (haladó roller eszközei)                       "onstabil", "novekedes", "vonzas"
#   13. cella: "onstabil"  |  14. cella: "novekedes"  |  15. cella: "vonzas"  |  16. cella: "kormanyzas"
# ======================================================================================================================

# ---------------------------------------------------------------------------------------------------------------------
# 1. lépés: a feladat
# ---------------------------------------------------------------------------------------------------------------------
MODE = "kormanyzas"      # 1. főfeladat (nulla sebesség): "kormanyzas" (a kormány nyomatékával) | "hajtas" (az első kerék hajtásával)
                             # 2. főfeladat (haladó roller):  "onstabil" (önstabil határok, animáció) | "novekedes" (növekedési ráta a sebességgel)
                             # 3. főfeladat (haladó roller):  "vonzas" (a vonzási tartomány feltérképezése)

VIZSGALAT = "szabalyozott"   # csak a "novekedes" és "vonzas" módban: melyik vizsgálat fusson (a lista a 14., illetve a 15. cellában is olvasható)
                             # novekedes: "szabalyozott" | "szabalyozott_kis"
                             # vonzas:    "szabalyozott" | "szabalyozott_kis" | "szabalyozatlan"

# ---------------------------------------------------------------------------------------------------------------------
# 2. lépés: a modell
# ---------------------------------------------------------------------------------------------------------------------
# Paraméterkészlet: a roller fizikai paraméterei [Dok. 3.2.5, 4.1]
# Paraméterkészlet 1: a PhD-értekezés (Horváth 2025); Paraméterkészlet 2: az AVEC-cikk (Horváth és Bachrathy 2026)
PARAM_SET = "auto"           # "parameterkeszlet1": PhD 3.1. táblázat (a kerekek tengely körüli tehetetlensége a KISEBB) -> data/bicycles/Parameterkeszlet1
                             # "parameterkeszlet2": AVEC 2026 cikk 1. táblázata (a tengely körüli a NAGYOBB: a két érték felcserélve) -> Parameterkeszlet2
                             # "mindketto": mindkettővel lefut (csak a haladó módokban: onstabil, novekedes, vonzas)
                             # "auto": kormanyzas/hajtas -> "parameterkeszlet1" (a PhD eredményeinek reprodukálásához), a haladó módok -> "parameterkeszlet2"

# Erősítéskészlet: a haladó roller szabályozójának erősítései (csak a "novekedes" és "vonzas" módban) [Dok. 5.3]
GAINS_VALASZTAS = "erositeskeszlet2"   # "erositeskeszlet1": Horváth nulla sebességű erősítései (stabil kb. 0,05 m/s-ig)
                                       # "erositeskeszlet2": Horváth és Bachrathy 2026, Table 2 (stabil 0,575 m/s fölött)
                                       # "erositeskeszlet3": erősítéskereséssel talált készlet a köztes sávra (stabil 0,285 m/s fölött)

# Sebességmodell (csak a haladó módokban) [Dok. 3.3.4, 4.1]
SEBESSEG = "allando"         # "allando": a hátsó kerék szögsebessége KINEMATIKAI KÉNYSZER (-v/R), a sebesség állandó: ez Horváth és Bachrathy (2026) cikkének modellje
                             # "szabad":  szabadon gördülő roller: a sebességet a hátsó kerék KEZDETI szögsebessége adja, később változhat (összehasonlításhoz)

# ---------------------------------------------------------------------------------------------------------------------
# 3. lépés: a feladat beállításai (csak a kiválasztott mód használja)
# ---------------------------------------------------------------------------------------------------------------------
# "kormanyzas" és "hajtas"
PHI_DOT0 = 0.025             # kezdeti dőlési sebesség [rad/s] (Horváth: 0.025)

# "onstabil" [Dok. 4.1]
V_FWD = 4.8                  # a bemutató szimuláció előre haladási sebessége [m/s] (AVEC 2026, Fig. 4: 4,8 m/s); a hátsó kerék szögsebessége: -V_FWD/R
T_DEMO = 20.0                # a bemutató szimuláció hossza [s] (ilyenkor a T_END helyett ez érvényes)
ZAVARAS_ONSTABIL = 0.15      # a bemutató kezdeti dőlési sebessége [rad/s] (a PHI_DOT0 helyett; 4,8 m/s-nál kb. 6 fokig dől; 0,3 rad/s fölött már kidől)
HATAR_KERESES = True         # a két stabilitási határ keresése (sebességpásztázás + bisekció időszimulációval, paraméterkészletenként ~1 perc)
V_MAX = 10.0                 # a pásztázás felső sebességhatára [m/s]

# "novekedes" és "vonzas" [Dok. 4.2, 5.1–5.3]
V_LISTA = None               # a vizsgált sebességek [m/s], pl. [0.3, 0.4]; None = a vizsgálat alapértelmezett listája (a vonzásnál rövid: egy pont percekig tart)

# ---------------------------------------------------------------------------------------------------------------------
# 4. lépés: a számítás felbontása
# ---------------------------------------------------------------------------------------------------------------------
# "kormanyzas", "hajtas", "onstabil" [Dok. 3.3.7]
SOLVER = "ida"               # "ida" (Sundials DAE, változó lépésköz) | "rk4" | "euler" (Horváth módszere; fix lépésköz)
H_STEP = None                # lépésköz RK4/Euler esetén [s]; None = automatikus (RK4: 5e-4 kormányzás, 2.5e-4 hajtás; Euler: 5e-5)
T_END = 5.0                  # szimuláció hossza [s]
DT_OUT = 0.01                # a kimenet időlépése [s]
RTOL = ATOL = 1e-4           # az IDA relatív és abszolút tolerancia
PAST = "nulla"               # RK4/Euler: a késleltetett jel múltja t < 0-ra: "nulla" (Horváth szerint) | "folytonos" (a kezdeti
                             # állapot folytatása visszafelé). Az IDA mindig folytonos múltat használ (Dok. 3.3.7).

# "vonzas" (az RK4-gyel számolt vizsgálatok felbontása)
T_VONZAS = None              # a futás hossza [s]; None = a vizsgálat alapértelmezése
H_VONZAS = None              # az RK4 lépésköze [s]; None = a vizsgálat alapértelmezése (a lépésköz-érzékenység vizsgálatához)
FELEZES_LEPES = None         # a bisekció lépésszáma; None = 10

# ---------------------------------------------------------------------------------------------------------------------
# 5. lépés: a megjelenítés
# ---------------------------------------------------------------------------------------------------------------------
ABRAK = True                 # a diagramok (időgörbék, σ(v), vonzási határ) kirajzolása; False: csak a szöveges kiírás
ABRAK_MENTES = True          # a diagramok mentése PNG-be az OUT_DIR mappába; False: az ábrák csak megjelennek (ha ABRAK = True)
SHOW_ANIMATION = True        # 3D animáció készítése és mentése GIF-be ("kormanyzas", "hajtas", "onstabil")
ANIM_T_END = 1.5             # a 3D animáció hossza [s] ("kormanyzas", "hajtas")
ANIM_T_ONSTABIL = 12.0       # a követő kamerás 3D animáció hossza [s] ("onstabil")
ANIM_GYORSITAS = 1.0         # "onstabil": az animáció lejátszási sebessége a valós időhöz képest (a lassú capsize kidőlés > 5,7 m/s-nál: pl. 4)
FPS = 20
CAM_ELEV, CAM_AZIM = 20, 35  # kamera (fok)
OUT_DIR = "eredmenyek"       # ide kerülnek a PNG/GIF fájlok

# ---------------------------------------------------------------------------------------------------------------------
# 6. rész: rögzített adatok
# ---------------------------------------------------------------------------------------------------------------------
# Erősítéskészlet 1: Horváth nulla sebességű erősítései (értekezés 3.4.1 és 3.4.2). NE módosítsd, ha reprodukálni akarod az eredményeit.
KORMANYZAS = dict(
    Kp_phi=-252.53, Kd_phi=-37.47,      # felső szint: kívánt kormányszög a dőlésből
    Kp_delta=10.0, Kd_delta=-5.0,       # alsó szint: kormánynyomaték (Kd_delta NEGATÍV!)
    Kp_wheel=10.0, Kd_wheel=1.0,        # első kerék rögzítése (tartja Φ_f = 0-n)
    tau=0.01)                           # időkésleltetés a felső szinten [s]
HAJTAS = dict(
    Kp_phi=-7.99, Kd_phi=-1.39,         # felső szint: kívánt kerékelfordulás a dőlésből
    Kp_wheel=-145.0, Kd_wheel=-30.0,    # alsó szint: hajtónyomaték
    Kp_steer=10.0, Kd_steer=1.0,        # kormány rögzítése δ = π/2-nél
    phi_ref=9.244e-3,                   # egyensúlyi dőlés δ = π/2-nél (x_KH = 0.01 miatt nem nulla)
    vartheta0=3.962e-3,                 # a hozzá tartozó bólintás (Horváth 3.94)
    tau=0.001)

# %% [Dok. 3.3.1] 2. Importok
import os
import sys
import time
import warnings
from pathlib import Path

import bicycleparameters as bp
import matplotlib
import numpy as np
import sympy as sm
import sympy.physics.mechanics as me
import symbrim as sb

try:                                          # notebookban / Interactive Window-ban fut?
    get_ipython()                              # noqa: F821
    IN_IPYTHON = True
except NameError:
    IN_IPYTHON = False
if not IN_IPYTHON and not os.environ.get("DISPLAY") and not os.environ.get("WAYLAND_DISPLAY"):
    matplotlib.use("Agg")                      # ablak nélküli futtatás (pl. tesztelés): csak fájlba ment
import matplotlib.pyplot as plt
from scipy.interpolate import CubicSpline

# a fájl saját mappája: innen olvassuk a data mappát és ide mentjük az ábrákat, bárhonnan indul a futtatás (notebookban a munkamappa)
SAJAT_MAPPA = Path(__file__).resolve().parent if "__file__" in globals() else Path.cwd()
if not (SAJAT_MAPPA / "data").is_dir():        # a notebookok almappából futtatva a data mappa egy szinttel feljebb van
    SAJAT_MAPPA = SAJAT_MAPPA.parent
# a symbrim tutorial szimulátora: keressük a saját mappában, a cwd-ben, a home-ban, a symbrim docs-ban
for _p in (SAJAT_MAPPA, Path.cwd(), Path.home(), Path.home() / "dev/symbrim/docs/tutorials"):
    if (_p / "simulator.py").exists():
        sys.path.insert(0, str(_p))
        break
from simulator import Simulator               # noqa: E402

assert MODE in ("kormanyzas", "hajtas", "onstabil", "novekedes", "vonzas"), "MODE: 'kormanyzas', 'hajtas', 'onstabil', 'novekedes' vagy 'vonzas'"
DEMO = MODE in ("kormanyzas", "hajtas", "onstabil")     # ezekben fut a bemutató szimuláció (8–11. cella); a novekedes és vonzas mód csak a 12–15. cellát használja
HALADO = MODE in ("onstabil", "novekedes", "vonzas")    # haladó roller
assert all(isinstance(b, bool) for b in (ABRAK, ABRAK_MENTES, SHOW_ANIMATION)), "ABRAK, ABRAK_MENTES és SHOW_ANIMATION: True vagy False"
assert SEBESSEG in ("allando", "szabad"), "SEBESSEG: 'allando' vagy 'szabad'"
MODEL = SEBESSEG if HALADO else "nulla"                  # "nulla": nulla sebesség (Horváth sebességbázisa) | "allando" | "szabad": haladó roller
assert SOLVER in ("ida", "rk4", "euler"), "SOLVER: 'ida', 'rk4' vagy 'euler'"
assert PAST in ("nulla", "folytonos"), "PAST: 'nulla' vagy 'folytonos'"
if PARAM_SET == "auto":
    PARAM_SET = "parameterkeszlet2" if HALADO else "parameterkeszlet1"
assert PARAM_SET in ("parameterkeszlet1", "parameterkeszlet2", "mindketto"), "PARAM_SET: 'parameterkeszlet1', 'parameterkeszlet2', 'mindketto' vagy 'auto'"
assert PARAM_SET != "mindketto" or HALADO, "PARAM_SET = 'mindketto' csak a haladó módokban (onstabil, novekedes, vonzas) használható"
SETS = ["parameterkeszlet2", "parameterkeszlet1"] if PARAM_SET == "mindketto" else [PARAM_SET]       # a használt paraméterkészletek
PARAM_NAMES = {"parameterkeszlet1": "Parameterkeszlet1", "parameterkeszlet2": "Parameterkeszlet2"}           # a data/bicycles/<név>/ mappák nevei
PARAM_CIMKE = {"parameterkeszlet1": "Paraméterkészlet 1", "parameterkeszlet2": "Paraméterkészlet 2"}         # a kiírásokban és az ábrákon használt név
CFG = {"kormanyzas": KORMANYZAS, "hajtas": HAJTAS}.get(MODE, dict(tau=0.0))           # a haladó módokban a szabályozó késleltetését a 12. cella adja
TAU = CFG["tau"]
if MODE == "onstabil":
    T_END = T_DEMO
    PHI_DOT0 = ZAVARAS_ONSTABIL
OUT_DIR = SAJAT_MAPPA / OUT_DIR              # relatív megadásnál a saját mappához képest; abszolút útvonal változatlan
OUT_DIR.mkdir(parents=True, exist_ok=True)


def abra_ment(fig, nev, dpi):
    """Az ábra mentése PNG-be az OUT_DIR mappába (ha ABRAK_MENTES = True)."""
    if ABRAK_MENTES:
        fig.savefig(OUT_DIR / nev, dpi=dpi)


print("mód:", MODE, "| paraméterkészlet:", PARAM_SET, "| modell:", MODEL, "| tau =", TAU, "s | megoldó:", SOLVER)

# %% [Dok. 3.2.5, 3.3.3] 3. Paraméterek betöltése a data/bicycles/<név>/Parameters/<név>Benchmark.txt fájlból
# A fájlok Horváth 3.1. táblázatából készültek (átváltás a Meijaard/Moore-konvencióra: x előre, y jobbra, z le,
# origó a hátsó kerék talajpontja, a tehetetlenségek a globális tengelyekben). Az átváltás szabályait a dokumentáció 3.2.4 szakasza írja le; a kész fájlok a data mappában vannak.
# Parameterkeszlet1: a PhD értékei; Parameterkeszlet2: ugyanaz, de a kerekek tehetetlensége felcserélve (AVEC 2026 cikk).
DATA_DIR = SAJAT_MAPPA / "data"                    # a notebook mellett kell lennie a data mappának


def parameterek_betoltese(halmaz):
    nev = PARAM_NAMES[halmaz]
    assert (DATA_DIR / "bicycles" / nev / "Parameters" / f"{nev}Benchmark.txt").exists(),         f"Nincs paraméterfájl: {DATA_DIR}/bicycles/{nev}/Parameters/{nev}Benchmark.txt (a data mappának a roller_notebook.py mellett, notebookban a munkamappában kell lennie)"
    return bp.Bicycle(nev, pathToData=DATA_DIR, forceRawCalc=False)


BIKE_PARAMS = {h: parameterek_betoltese(h) for h in SETS}      # halmaz -> Bicycle
bike_params = BIKE_PARAMS[SETS[0]]                               # az első (a bemutató szimuláció) paraméterkészlete
PARAM_NAME = PARAM_NAMES[SETS[0]]
LAM = float(bike_params.parameters["Benchmark"]["lam"])
R_REAR = float(bike_params.parameters["Benchmark"]["rR"])     # hátsó kerék sugara

# %% [Dok. 3.3.2, 3.3.4] 4. A modell felépítése (a SymBRiM négylépéses munkafolyamata)
bicycle_def = sb.WhippleBicycle("my_bike")
bicycle_def.rear_frame = sb.RigidRearFrame.from_convention("moore", "rear_frame")
bicycle_def.rear_wheel = sb.KnifeEdgeWheel("rear_wheel")
bicycle_def.rear_tire = sb.NonHolonomicTire("rear_tire")
bicycle_def.ground = sb.FlatGround("ground")
bicycle_def.front_frame = sb.RigidFrontFrame("front_frame")
bicycle_def.front_wheel = sb.KnifeEdgeWheel("front_wheel")
bicycle_def.front_tire = sb.NonHolonomicTire("front_tire")
bicycle_def.define_connections()
bicycle_def.define_objects()
bicycle_def.define_kinematics()
bicycle_def.define_loads()
bicycle_def.define_constraints()
normal = bicycle_def.ground.get_normal(bicycle_def.ground.origin)
g = sm.symbols("g")
v_fwd = sm.Symbol("v_fwd")                   # a haladási sebesség (csak a MODEL = "allando" egyenleteiben szerepel)
steer_torque = me.dynamicsymbols("steer_torque")
drive_torque = me.dynamicsymbols("drive_torque")


def rendszer_epit(modell):
    """A SymPy System: terhek, beavatkozó nyomatékok, függő/független mennyiségek, mozgásegyenletek (Kane-módszer).
    q = [x, y, yaw, roll, pitch, hátsó kerék, kormány, első kerék]   (Moore konvenció); a bólintás (q4) függő koordináta.
    A független SEBESSÉGEK a modell fajtája szerint:
      "nulla":   dőlés-, kormány-, első kerék sebessége (u3, u6, u7): Horváth választása [Dok. 3.3.4]; kormány- és hajtónyomaték
      "szabad":  dőlés-, kormány-, HÁTSÓ kerék sebessége (u3, u6, u5): szabadon gördülő haladó roller; csak kormánynyomaték
      "allando": dőlés- és kormánysebesség (u3, u6); a hátsó kerék szögsebessége KÉNYSZER: u5 = -v/R. Ez a cikk 6 kényszere
                 (4 gördülési, a bólintás deriváltja és a hátsó kerék sebessége), így 8 - 6 = 2 pszeudosebesség marad. Csak kormánynyomaték.
      "rogzitett": nulla sebesség, az első kerék nem forog (kényszer: u7 = 0): Horváth redukált modellje a kormányzáshoz, 2 pszeudosebesség
                 (dőlés, kormány). Csak kormánynyomaték; a 16. cella linearizált összevetése használja [Dok. 3.5.1]."""
    sys_ = bicycle_def.to_system()
    sys_.apply_uniform_gravity(-g * normal)
    # kormánynyomaték: a kormányegységre hat, a reakció a hátsó vázon (Horváth: M_h, M_b)
    sys_.add_actuators(me.TorqueActuator(
        steer_torque, bicycle_def.rear_frame.steer_hub.axis,
        bicycle_def.front_frame.steer_hub.frame, bicycle_def.rear_frame.steer_hub.frame))
    if modell == "nulla":
        # hajtónyomaték: az első kerékre hat, a reakció a kormányegységen (Horváth: M_f, M_h)
        sys_.add_actuators(me.TorqueActuator(
            drive_torque, bicycle_def.front_frame.wheel_hub.axis,
            bicycle_def.front_wheel.frame, bicycle_def.front_frame.wheel_hub.frame))
    u = bicycle_def.u
    sys_.q_ind = [*bicycle_def.q[:4], *bicycle_def.q[5:]]
    sys_.q_dep = [bicycle_def.q[4]]
    if modell == "nulla":                    # a hátsó kerék sebessége (u5) függő; így a tömegmátrix kondicionáltsága delta = pi/2-nél is jó (Dok. 3.3.4)
        sys_.u_ind, sys_.u_dep = [u[3], u[6], u[7]], [*u[:3], u[4], u[5]]
    elif modell == "rogzitett":              # Horváth redukált modellje: az első kerék szögsebessége KÉNYSZER: u7 = 0
        sys_.u_ind, sys_.u_dep = [u[3], u[6]], [*u[:3], u[4], u[5], u[7]]
        eddigi = list(sys_.velocity_constraints)
        sys_.add_nonholonomic_constraints(u[7])
        sys_.velocity_constraints = eddigi + [u[7]]
    elif modell == "szabad":
        sys_.u_ind, sys_.u_dep = [u[3], u[6], u[5]], [*u[:3], u[4], u[7]]
    else:
        sys_.u_ind, sys_.u_dep = [u[3], u[6]], [*u[:3], u[4], u[5], u[7]]
        kenyszer = u[5] + v_fwd / R_REAR                          # a hátsó kerék szögsebessége -v/R (R_REAR: a hátsó kerék sugara; Moore-előjel: előre gördüléskor negatív)
        eddigi = list(sys_.velocity_constraints)
        sys_.add_nonholonomic_constraints(kenyszer)
        sys_.velocity_constraints = eddigi + [kenyszer]                # a to_system explicit sebességi kényszereket tárol, ezt is fel kell venni
    sys_.validate_system()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        sys_.form_eoms(constraint_solver="CRAMER")
    return sys_


system_def = rendszer_epit(MODEL)

# %% [Dok. 3.3.3] 5. Paraméterek betöltése és a hiányzó (csak kirajzoláshoz kellő) szimbólumok
def konstansok(bp_obj, v=0.0):
    """A modell konstansai egy paraméterkészletből (BicycleParameters objektum) + a csak kirajzoláshoz kellő szimbólumok; v: a sebesség (MODEL = "allando")."""
    c = bicycle_def.get_param_values(bp_obj)
    c[g] = 9.81
    if MODEL == "allando":
        c[v_fwd] = v
    c.update({
        bicycle_def.rear_frame.symbols["l_bbx"]: 0.65,      # csak a kirajzolt váz törésponti helye
        bicycle_def.rear_frame.symbols["l_bbz"]: 0.15,
        bicycle_def.front_frame.symbols["d6"]: 0.1,          # markolatok (csak kirajzolás)
        bicycle_def.front_frame.symbols["d7"]: 0.2,
        bicycle_def.front_frame.symbols["d8"]: -0.4,
    })
    hianyzo = bicycle_def.get_all_symbols().difference(c.keys())
    for _s in hianyzo:                                       # pl. nyereg (d4, d5): a dinamikát nem érinti
        c[_s] = 0.5
    return c, hianyzo


constants_def, missing_symbols = konstansok(bike_params, V_FWD if MODE == "onstabil" else 0.0)
print("kézzel pótolt, csak rajzolási szimbólumok:", sorted(map(str, missing_symbols)))

# %% [Dok. 3.3.5] 6. Szimulátor, indexek, kezdeti feltételek
sim_def = Simulator(system_def)
sim_def.constants = constants_def

q_list, u_list = list(system_def.q), list(system_def.u)
n_q = len(q_list)
roll_angle_idx = q_list.index(bicycle_def.q[3])
pitch_idx = q_list.index(bicycle_def.q[4])
steer_angle_idx = q_list.index(bicycle_def.q[6])
front_wheel_angle_idx = q_list.index(bicycle_def.q[7])
rear_wheel_angle_idx = q_list.index(bicycle_def.q[5])
roll_rate_idx = n_q + u_list.index(bicycle_def.u[3])
steer_rate_idx = n_q + u_list.index(bicycle_def.u[6])
front_wheel_rate_idx = n_q + u_list.index(bicycle_def.u[7])

ic = {xi: 0.0 for xi in system_def.q.col_join(system_def.u)}
ic[bicycle_def.u[3]] = PHI_DOT0                           # kezdeti dőlési sebesség (a "lökés")
if MODE == "hajtas":
    # Horváth: delta_H = +pi/2, ami a Moore-konvencióban delta = -pi/2; phi és vartheta az egyensúlyi érték.
    # A bólintás a symbrimben a kormánytengelyhez viszonyított: q5 = lambda - vartheta_Horvath.
    ic[bicycle_def.q[6]] = -np.pi / 2
    ic[bicycle_def.q[3]] = CFG["phi_ref"]
    ic[bicycle_def.q[4]] = LAM - CFG["vartheta0"]            # a függő koordinátát a kényszerből számolja
    # Horváth (3.94): X = Y = 0, vagyis a hátsó kerék KÖZÉPPONTJA van az origóban (a symbrim y a talajpont)
    ic[bicycle_def.q[1]] = -R_REAR * np.sin(CFG["phi_ref"])
if MODE == "onstabil":
    # szabályozatlan roller: az előre haladási sebességet a HÁTSÓ kerék szögsebessége adja, mint a cikkben
    # (a Moore-konvencióban előre gördüléskor NEGATÍV: z lefelé, y jobbra); "allando" modellben ez kényszer is, "szabad"-ban csak a kezdeti érték
    ic[bicycle_def.u[5]] = -V_FWD / R_REAR
sim_def.initial_conditions = ic

# %% [Dok. 3.3.6, 3.3.7] 7. Szabályozók és időkésleltetés
# Horváth képletei: (3.87)-(3.89) kormányzás, (3.91)-(3.93) hajtás. Jelölések (Horváth → kód):
#   kormányzás: K_pφ=Kp_phi, K_dφ=Kd_phi, K_pδ=Kp_delta, K_dδ=Kd_delta, K_psf=Kp_wheel, K_dsf=Kd_wheel
#   hajtás:     K_pd=Kp_phi,  K_dd=Kd_phi,  K_pdf=Kp_wheel, K_ddf=Kd_wheel, K_ps=Kp_steer, K_ds=Kd_steer
# ELŐJEL-KONVENCIÓ [Dok. 3.2.2, 3.3.6]: Horváth z felfelé/y balra, a symbrim (Moore) z lefelé/y jobbra.
# A két rendszer egymás 180 fokos elforgatottja az x tengely körül:
#   dőlés phi: azonos előjel | kormányszög, első kerék szöge, bólintás, yaw: ELLENTÉTES | nyomatékok: ELLENTÉTES
# Ezért Horváth képletei a symbrim-változókra átírva:
#   kormányzás: delta_des = +Kp_phi*phi + Kd_phi*phi_dot     (Horváthnál "-")   [alsó szint alakja változatlan]
#   hajtás:     Phi_des   = +Kp_phi*(phi - phi_ref) + Kd_phi*phi_dot            [alsó szint alakja változatlan]

class KesleltetettJel:
    """A dőlés és dőlési sebesség múltbeli értékei (időkésleltetéshez). A DAE-megoldó időben néha
    visszalép, ilyenkor a korábbi "jövőbeli" mintákat eldobjuk. A múlt t < 0-ra a kezdeti érték (folytonos;
    az IDA nem viseli el, ha a késleltetett jel ugrik)."""

    def __init__(self, dt_min):
        self.t, self.phi, self.dphi, self.dt_min = [], [], [], dt_min

    def reset(self):
        self.t.clear(); self.phi.clear(); self.dphi.clear()

    def frissit(self, t, phi, dphi):
        while self.t and self.t[-1] > t:
            self.t.pop(); self.phi.pop(); self.dphi.pop()
        if self.t and t == self.t[-1]:                      # ugyanaz az időpont (Newton-iteráció): utolsó érték
            self.phi[-1], self.dphi[-1] = phi, dphi
        elif not self.t or t >= self.t[-1] + self.dt_min:
            self.t.append(t); self.phi.append(phi); self.dphi.append(dphi)

    def kesleltetett(self, t, tau, phi_now, dphi_now):
        if tau <= 0.0:
            return phi_now, dphi_now
        return np.interp(t - tau, self.t, self.phi), np.interp(t - tau, self.t, self.dphi)


history = KesleltetettJel(dt_min=min(5e-4, TAU / 5) if TAU > 0 else 5e-4)
_cache = {"t": None, "x": None, "u": (0.0, 0.0)}


def nyomatekok(t, x):
    """(steer_torque, drive_torque) a symbrim (Moore) előjelével. Egy (t, x)-re egyszer számol."""
    if MODE == "onstabil":                                       # szabályozatlan roller: nincs beavatkozás
        return 0.0, 0.0
    if _cache["t"] == t and np.array_equal(_cache["x"], x):
        return _cache["u"]
    phi, dphi = x[roll_angle_idx], x[roll_rate_idx]
    history.frissit(t, phi, dphi)
    phi_d, dphi_d = history.kesleltetett(t, TAU, phi, dphi)      # a felső szintben késleltetett dőlés
    delta, ddelta = x[steer_angle_idx], x[steer_rate_idx]
    Phi_f, dPhi_f = x[front_wheel_angle_idx], x[front_wheel_rate_idx]
    if MODE == "kormanyzas":
        c = KORMANYZAS
        delta_des = c["Kp_phi"] * phi_d + c["Kd_phi"] * dphi_d                    # <-- Horváthnál mínusz: az előjel megfordul (Dok. 3.2.2, 3.3.6)
        ms = -c["Kp_delta"] * (delta - delta_des) - c["Kd_delta"] * ddelta
        md = -c["Kp_wheel"] * Phi_f - c["Kd_wheel"] * dPhi_f                       # kerék rögzítése
    else:
        c = HAJTAS
        Phi_des = c["Kp_phi"] * (phi_d - c["phi_ref"]) + c["Kd_phi"] * dphi_d      # <-- Horváthnál mínusz: az előjel megfordul (Dok. 3.2.2, 3.3.6)
        md = -c["Kp_wheel"] * (Phi_f - Phi_des) - c["Kd_wheel"] * dPhi_f
        ms = -c["Kp_steer"] * (delta + np.pi / 2) - c["Kd_steer"] * ddelta         # kormány tartása (delta = -pi/2)
    _cache.update(t=t, x=np.array(x, copy=True), u=(float(ms), float(md)))
    return _cache["u"]


sim_def.inputs = {steer_torque: lambda t, x: nyomatekok(t, x)[0]}
if MODEL == "nulla":                                          # a haladó modellekben nincs hajtónyomaték
    sim_def.inputs[drive_torque] = lambda t, x: nyomatekok(t, x)[1]

# %% [Dok. 3.3.7] 8. A szimuláció futtatása (Sundials IDA vagy fix lépésközű RK4 / explicit Euler)
if DEMO:
    class KesleltetettFix:
        """Késleltetett jel a fix lépésközű megoldókhoz: a már kiszámolt pályából (h lépésköz) lineárisan interpolál.
        Ugyanaz a felülete, mint a KesleltetettJel-nek, ezért a szabályozó (nyomatekok) változatlan.
        A múlt t < 0-ra: `past` = (phi, phi_dot)  (PAST = "nulla": Horváth szerint; "folytonos": a kezdeti állapot)."""

        def __init__(self, h, n_steps, past):
            self.h, self.k, self.past = h, 0, past
            self.phi, self.dphi = np.zeros(n_steps + 1), np.zeros(n_steps + 1)

        def rogzit(self, k, phi, dphi):                         # a k-adik (elfogadott) lépés állapota
            self.k, self.phi[k], self.dphi[k] = k, phi, dphi

        def frissit(self, t, phi, dphi):                        # (az IDA-s pufferrel közös felület; itt nem kell)
            pass

        def kesleltetett(self, t, tau, phi_now, dphi_now):
            if tau <= 0.0:
                return phi_now, dphi_now
            tq = t - tau
            if tq < 0.0:
                return self.past
            f = tq / self.h
            j = min(int(f), self.k)
            if j >= self.k:
                return self.phi[self.k], self.dphi[self.k]
            a = f - j
            return ((1 - a) * self.phi[j] + a * self.phi[j + 1], (1 - a) * self.dphi[j] + a * self.dphi[j + 1])


    def fix_lepesu_megoldo(modszer, h):
        """Explicit RK4 vagy explicit Euler fix h lépésközzel. Az eredményt a sim_def-be írja (sim_def.t, sim_def.x),
        így a következő cellák (ábrák, 3D animáció) mindkét megoldónál ugyanúgy működnek."""
        global history
        n_steps = int(round(T_END / h))
        x_names = system_def.q.col_join(system_def.u)
        T = np.arange(n_steps + 1) * h
        X = np.zeros((n_steps + 1, len(x_names)))
        X[0] = [sim_def.initial_conditions[xi] for xi in x_names]         # a konzisztens kezdeti állapot
        if PAST == "nulla":          # Horváth: nulla múlt (hajtásnál az egyensúlyi dőlés)
            past = (HAJTAS["phi_ref"], 0.0) if MODE == "hajtas" else (0.0, 0.0)
        else:                        # folytonos múlt: a kezdeti állapot
            past = (X[0, roll_angle_idx], X[0, roll_rate_idx])
        history = KesleltetettFix(h, n_steps, past)
        for k in range(n_steps):
            history.rogzit(k, X[k, roll_angle_idx], X[k, roll_rate_idx])
            t, x = T[k], X[k]
            k1 = sim_def.eval_rhs(t, x)
            if modszer == "euler":
                X[k + 1] = x + h * k1
            else:
                k2 = sim_def.eval_rhs(t + h / 2, x + h / 2 * k1)
                k3 = sim_def.eval_rhs(t + h / 2, x + h / 2 * k2)
                k4 = sim_def.eval_rhs(t + h, x + h * k3)
                X[k + 1] = x + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
            if not np.all(np.isfinite(X[k + 1])) or abs(X[k + 1, roll_angle_idx]) > 1.45:
                n_steps = k + 1                                     # kidőlt: itt leállunk
                break
        sim_def._t, sim_def._x = T[:n_steps + 1], X[:n_steps + 1].T      # ugyanaz a tárolás, mint a Simulator.solve-ban


    history.reset()
    _cache.update(t=None, x=None)
    sim_def.initialize()
    print("konzisztens kezdeti pitch q5 =", sim_def.initial_conditions[bicycle_def.q[4]])
    if SOLVER == "ida":
        sim_def.solve(np.arange(0, T_END + 1e-9, DT_OUT), solver="dae", rtol=RTOL, atol=ATOL)
    else:
        H = H_STEP or (5e-5 if SOLVER == "euler" else {"kormanyzas": 5e-4, "hajtas": 2.5e-4, "onstabil": 5e-3}[MODE])
        print(f"{SOLVER.upper()}: h = {H:g} s, a késleltetés múltja: {PAST}")
        fix_lepesu_megoldo(SOLVER, H)
    print("a szimuláció eddig jutott: t =", sim_def.t[-1], "s")

# %% [Dok. 3.3.8] 9. Eredmények Horváth változóiban (z felfelé, y balra): ugyanabban a konvencióban, mint az értekezés ábrái
if DEMO:
    t_vals, X_sol = sim_def.t, sim_def.x
    # Horváth X, Y: a hátsó kerék KÖZÉPPONTJA (3.11); a symbrim x, y: a talajérintkezési pont.
    # A középpont R sin(phi)-vel oldalra esik; y_H = -y_S.
    _psi, _sphi = X_sol[q_list.index(bicycle_def.q[2])], np.sin(X_sol[roll_angle_idx])
    eredm = dict(
        X=X_sol[q_list.index(bicycle_def.q[0])] - R_REAR * np.sin(_psi) * _sphi,
        Y=-(X_sol[q_list.index(bicycle_def.q[1])] + R_REAR * np.cos(_psi) * _sphi),
        yaw=-X_sol[q_list.index(bicycle_def.q[2])],
        phi=X_sol[roll_angle_idx], delta=-X_sol[steer_angle_idx],
        vartheta=LAM - X_sol[pitch_idx],                          # a symbrim bólintása a kormánytengelyhez viszonyított
        Phi_f=-X_sol[front_wheel_angle_idx], Phi_r=-X_sol[rear_wheel_angle_idx],
        phi_dot=X_sol[roll_rate_idx], delta_dot=-X_sol[steer_rate_idx], Phi_f_dot=-X_sol[front_wheel_rate_idx],
    )
    finished = t_vals[-1] >= T_END - 1e-6
    if MODE == "onstabil":                                           # a nyers jelek (Horváth változóiban) mentése
        np.savez(OUT_DIR / f"onstabil_v{V_FWD}_{SEBESSEG}_{SETS[0]}.npz", t=t_vals, **eredm)
    if MODE == "kormanyzas":
        stable = finished and abs(eredm["phi"][-1]) < 1e-3 and abs(eredm["delta"][-1]) < 1e-2
        print(f"KORMÁNYZÁS: {'STABIL' if stable else 'INSTABIL'} | t_end = {t_vals[-1]:.2f} s | "
              f"max|phi| = {np.abs(eredm['phi']).max():.4f} rad | max|delta| = {np.abs(eredm['delta']).max():.3f} rad "
              f"(Horváth: > 0.2) | phi(T) = {eredm['phi'][-1]:.2e}")
    elif MODE == "onstabil":
        print(f"SZABÁLYOZATLAN ROLLER: v = {V_FWD} m/s, paraméterkészlet: {SETS[0]} | t_end = {t_vals[-1]:.2f} s | "
              f"max|phi| = {np.abs(eredm['phi']).max():.4f} rad | phi(T) = {eredm['phi'][-1]:.2e} rad | "
              f"max|delta| = {np.abs(eredm['delta']).max():.4f} rad | delta(T) = {eredm['delta'][-1]:.2e} rad")
    else:
        stable = finished and abs(eredm["phi"][-1] - HAJTAS["phi_ref"]) < 1e-3
        print(f"HAJTÁS: {'STABIL' if stable else 'INSTABIL'} | t_end = {t_vals[-1]:.2f} s | "
              f"phi(T) = {eredm['phi'][-1]:.5f} (cél: {HAJTAS['phi_ref']}) | "
              f"delta(T) - pi/2 = {eredm['delta'][-1] - np.pi / 2:+.5f} rad | vartheta(T) = {eredm['vartheta'][-1]:.5f} "
              f"(Horváth: 3.962e-3)")

# %% [Dok. 3.3.8, 3.4.1–3.4.2] 10. Ábrák: (a) dőlésszög és kormányszög, (b) Horváth 3.36–3.39. ábrájának 10 panelje
if DEMO and ABRAK:
    fig1, ax = plt.subplots(figsize=(10, 5))
    ax.plot(t_vals, eredm["phi"], label="Dőlésszög (φ)", color="blue", lw=2)
    ax.plot(t_vals, eredm["delta"], label="Kormányszög (δ, Horváth-előjel)", color="red", ls="--", lw=2)
    ax.axhline(0, color="k", lw=1, ls=":")
    ax.set_xlabel("Idő [s]"); ax.set_ylabel("Szög [rad]"); ax.grid(alpha=0.5); ax.legend()
    ax.set_xlim(0, t_vals[-1])
    fig1.tight_layout(); abra_ment(fig1, f"{MODE}_phi_delta.png", 200)

    # a panelek sorrendje és tartalma Horváth 3.36. és 3.39. ábrájáéval azonos: (a) X és Y, (b) ψ, (c) φ, (d) δ, (e) Φ_f, (f) Φ_r, (g) ϑ, (h–j) sebességek
    fig2, axs = plt.subplots(5, 2, figsize=(11, 13), sharex=True)
    panels = [("helyzet $X$, $Y$ [m]", [("X", "$X$", 1.8), ("Y", "$Y$", 0.8)]),
              ("yaw $\\psi$ [rad]", [("yaw", None, 1.5)]),
              ("dőlés $\\varphi$ [rad]", [("phi", None, 1.5)]),
              ("kormányszög $\\delta$ [rad]", [("delta", None, 1.5)]),
              ("első kerék $\\Phi_\\mathrm{f}$ [rad]", [("Phi_f", None, 1.5)]),
              ("hátsó kerék $\\Phi_\\mathrm{r}$ [rad]", [("Phi_r", None, 1.5)]),
              ("bólintás $\\vartheta$ [rad]", [("vartheta", None, 1.5)]),
              ("dőlési seb. $\\sigma_1$ [rad/s]", [("phi_dot", None, 1.5)]),
              ("kormány seb. $\\sigma_2$ [rad/s]", [("delta_dot", None, 1.5)]),
              ("első kerék seb. $\\sigma_3$ [rad/s]", [("Phi_f_dot", None, 1.5)])]
    for n, (a, (ylabel, series)) in enumerate(zip(axs.flat, panels)):
        for key, lab, lw in series:
            a.plot(t_vals, eredm[key], label=lab, lw=lw, color="tab:blue")
        a.set_ylabel(ylabel, fontsize=9); a.grid(alpha=0.3)
        a.set_title(f"({'abcdefghij'[n]})", loc="left", fontsize=10, pad=3)       # a panel betűjele (mint Horváthnál, a tengely fölött)
        if len(series) > 1:
            a.legend(fontsize=8, loc="upper right")
    for a in axs[-1]:
        a.set_xlabel("$t$ [s]")
    axs[0, 0].set_xlim(0, min(t_vals[-1], 2.5 if MODE == "hajtas" else t_vals[-1]))    # Horváth 3.39. ábrája 2,5 s-ig tart
    fig2.tight_layout(); abra_ment(fig2, f"{MODE}_panel_abra.png", 110)
    plt.show()

# %% [Dok. 3.3.8, 3.4.3] 11. 3D animáció (symmeplot) és GIF mentés; a haladó (szabályozatlan) rollerhez követő kamerával
if SHOW_ANIMATION and DEMO:
    from symbrim.utilities.plotting import Plotter

    KOVETO = MODE == "onstabil"                                 # a haladó rollert a kamera követi (a talajrács "elcsúszik" alatta)
    t_anim = min(ANIM_T_ONSTABIL if KOVETO else ANIM_T_END, t_vals[-1])
    x_eval = CubicSpline(t_vals, X_sol.T)                       # a megoldás interpolálása
    r_eval = CubicSpline(t_vals, np.zeros((len(t_vals), len(sim_def.inputs))))    # a nyomatékokat nem rajzoljuk, csak a szimbólumok kellenek
    p, p_vals = zip(*sim_def.constants.items())

    fig3, ax3 = plt.subplots(subplot_kw={"projection": "3d"}, figsize=(6, 6))
    plotter = Plotter.from_model(bicycle_def, ax=ax3)
    if KOVETO:
        # a világ origójának két koordinátatengelye (az inertiális keret és a "ground" modell kerete) rajzolva maradna az origóban;
        # a követő kamera elhagyja őket, ezért kivesszük a jelenetből (a lambdify_system előtt)
        plotter._children.pop(0)
        _bike_plot = plotter._children[0]
        _bike_plot._children[:] = [c for c in _bike_plot._children if getattr(c, "name", "") != "ground"]
    plotter.lambdify_system((system_def.q[:] + system_def.u[:], list(sim_def.inputs.keys()), p))
    plotter.evaluate_system(x_eval(0.0), r_eval(0.0), p_vals)
    plotter.plot()
    if KOVETO:
        xi, yi = q_list.index(bicycle_def.q[0]), q_list.index(bicycle_def.q[1])
        talaj = []                                              # az aktuális talajrács (minden képkockán újrarajzoljuk)
        felirat = fig3.text(0.04, 0.94, "", fontsize=11)               # az ábra szintjén (a 3D tengelyen a text2D nem látszik)

        def kamera(ti):
            """A kamera a hátsó kerék talajérintkezési pontja körül marad: a tengelyhatárok és a talajrács követik a rollert."""
            x = x_eval(ti)
            xc, yc = x[xi], x[yi]
            ax3.set_xlim(xc - 1.2, xc + 1.6); ax3.set_ylim(yc - 1.4, yc + 1.4); ax3.set_zlim(-0.9, 0.1)
            for w in talaj:
                w.remove()
            talaj.clear()
            gx = np.arange(np.floor((xc - 1.4) / 0.25) * 0.25, xc + 1.8, 0.25)    # a rács 0,25 m többszörösein áll: elcsúszik
            gy = np.arange(np.floor((yc - 1.6) / 0.25) * 0.25, yc + 1.6, 0.25)    # a roller alatt, így látszik a haladás
            Xg, Yg = np.meshgrid(gx, gy)
            talaj.append(ax3.plot_wireframe(Xg, Yg, np.zeros_like(Xg), color="k", alpha=0.3, rstride=1, cstride=1))
            felirat.set_text(f"t = {ti:.1f} s    v = {V_FWD} m/s    dőlés φ = {np.degrees(x[roll_angle_idx]):+.1f}°"
                             + (f"    (×{ANIM_GYORSITAS:g} gyorsítva)" if ANIM_GYORSITAS != 1 else ""))

        kamera(0.0)
    else:
        Xg, Yg = np.meshgrid(np.arange(-0.4, 1.41, 0.25), np.arange(-0.9, 0.91, 0.25))
        ax3.plot_wireframe(Xg, Yg, np.zeros_like(Xg), color="k", alpha=0.3, rstride=1, cstride=1)
        # Moore: z lefelé. A tengelyeket nem invertáljuk, inkább a kamerát forgatjuk 180 fokkal (roll=180)
        ax3.set_xlim(-0.4, 1.4); ax3.set_ylim(-0.9, 0.9); ax3.set_zlim(-0.9, 0.1)
    ax3.view_init(CAM_ELEV, CAM_AZIM, roll=180)
    ax3.set_aspect("equal"); ax3.axis("off")

    def kepkocka(ti):
        if KOVETO:
            kamera(ti)
        return x_eval(ti), r_eval(ti), p_vals

    gyors = ANIM_GYORSITAS if KOVETO else 1.0                   # a képkockák közötti szimulációs idő = gyors / FPS
    ani = plotter.animate(kepkocka, frames=np.arange(0, t_anim, gyors / FPS), blit=False)
    ani.save(str(OUT_DIR / f"{MODE}_3d.gif"), writer="pillow", fps=FPS)
    print("GIF mentve:", OUT_DIR / f"{MODE}_3d.gif")
    if IN_IPYTHON:                                              # notebook / interactive window
        from IPython.display import HTML, display
        plt.close(fig3)                                         # ne jelenjen meg az állókép is
        display(HTML(ani.to_jshtml(fps=FPS)))
    else:
        plt.show()

# %% [Dok. 4, 5] 12. Haladó roller: közös eszközök (kezdőállapot, gyors jobb oldal, RK4 késleltetéssel, szabályozó)
# A 13–15. cella (önstabil határok, növekedési ráta, vonzási tartomány) ezekkel dolgozik. A roller v sebességgel egyenesen halad: a sebességet
# a HÁTSÓ kerék szögsebessége adja (Moore-konvenció: előre gördüléskor -v/R), mint Horváth és Bachrathy (2026) cikkében. SEBESSEG = "allando":
# ez kinematikai kényszer (a sebesség állandó, a 4. cella rendszer_epit függvénye); SEBESSEG = "szabad": csak a kezdeti érték. A zavarás a kezdeti dőlési sebesség.
if MODE in ("onstabil", "novekedes", "vonzas"):
    from scipy.integrate import solve_ivp

    x_nevek = system_def.q.col_join(system_def.u)
    dinamika_idx = [roll_angle_idx, steer_angle_idx, roll_rate_idx, steer_rate_idx]   # a dőlés-kormányzás alrendszer állapotai
    LEALLASI_SZOG = 1.45          # [rad] (83°) az RK4 leáll, ha a dőlés ezt túllépi. Két feltétel: a futás a szingularitás előtt álljon meg, de a roller addigra már
                                  # kidőljön (83°-nál gyakorlatilag fekszik). A dőlés a yaw-roll-pitch szögsor középső szöge, ezért phi = pi/2 (1,571 rad) körül a
                                  # mozgásegyenlet szinguláris (a tömegmátrix kondíciószáma 1,45 rad-nál kb. 25, 1,55-nél kb. 140, pi/2-nél 1e8 fölött, v = 4,8 m/s-nál).

    # Erősítéskészlet 1: Horváth nulla sebességű erősítései (a KORMANYZAS szótárból)
    # Erősítéskészlet 2: a cikk (Horváth és Bachrathy, 2026) Table 2 erősítései (v = 1 m/s-ra, tau = 10 ms-ra optimalizálva)
    # Erősítéskészlet 3: erősítéskereséssel talált készlet a 0,3–0,575 m/s sávra [Dok. 5.3]
    ERESITES = {"erositeskeszlet1": {k: KORMANYZAS[k] for k in ("Kp_phi", "Kd_phi", "Kp_delta", "Kd_delta")},
                "erositeskeszlet2": dict(Kp_phi=-33.0, Kd_phi=-8.0, Kp_delta=-2.0, Kd_delta=2.0),
                "erositeskeszlet3": dict(Kp_phi=-14.9, Kd_phi=-3.2, Kp_delta=-117.1, Kd_delta=11.6)}
    TAU_CIKK = 0.01               # a cikk visszacsatolási késleltetése [s]

    def uj_szimulator(bp_obj):
        """Külön Simulator az adott paraméterkészlethez (a rendszer ugyanaz, más konstansok; nincs beavatkozás). A sebességet a kezdoallapot állítja be."""
        s = Simulator(system_def)
        s.constants = konstansok(bp_obj)[0]
        s.inputs = {steer_torque: lambda t, x: 0.0}
        s.initial_conditions = {xi: 0.0 for xi in x_nevek}
        s.initialize()
        s.x_nevek = x_nevek                              # az állapotvektor sorrendje
        return s

    def sebesseg_beallit(sim, v):
        """MODEL = "allando": a hátsó kerék kényszerének sebessége (v_fwd konstans); a szimulátort nem kell újraépíteni (ugyanazok a kulcsok)."""
        if MODEL == "allando":
            c = dict(sim.constants)
            c[v_fwd] = v
            sim.constants = c

    def kezdoallapot(sim, v, phi_dot):
        """Konzisztens egyenes menet v sebességgel (a függő bólintást és sebességeket a kényszerekből számoljuk). A hátsó kerék szögsebessége -v/R."""
        sebesseg_beallit(sim, v)
        ic0 = {xi: 0.0 for xi in sim.x_nevek}
        ic0[bicycle_def.u[5]] = -v / R_REAR
        ic0[bicycle_def.u[3]] = phi_dot
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            sim.initial_conditions = ic0                      # a setter megoldja a kényszereket (azonos kulcsok esetén)
        return np.array([sim.initial_conditions[xi] for xi in sim.x_nevek])

    def jobb_oldal(sim, t, x, ms, md):
        """x' = M(x)^-1 f(x, nyomatékok); ms: kormánynyomaték, md: hajtónyomaték (a symbrim előjelével)."""
        mm, ff = sim._eval_eoms_matrices(t, x, sim._p_vals, np.array([ms, md][:len(sim.inputs)]))     # a kényszeres modellben nincs hajtónyomaték
        return np.linalg.solve(mm.reshape(len(x), len(x)), ff.reshape(len(x)))

    def szabalyozatlan(t, x, kesl):
        return 0.0, 0.0

    def haladasi_szabalyozo(c):
        """A kormányzó szabályozó haladáskor (Moore-változókkal, mint a 7. cella): csak kormánynyomaték (hajtónyomaték nincs)."""
        def nyomatek(t, x, kesl):
            delta_des = c["Kp_phi"] * kesl[0] + c["Kd_phi"] * kesl[1]
            ms = -c["Kp_delta"] * (x[steer_angle_idx] - delta_des) - c["Kd_delta"] * x[steer_rate_idx]
            return ms, 0.0
        return nyomatek

    def rk4_futas(sim, x0, nyomatek, T, h, tau=0.0, mult=(0.0, 0.0)):
        """Fix lépésközű RK4 valódi időkésleltetéssel (a késleltetett dőlés és dőlési sebesség a már kiszámolt pályából, lineáris interpolációval;
        t < 0-ra a múlt `mult` = (dőlés, dőlési sebesség), Horváth szerint nulla). nyomatek(t, x, (phi_k, dphi_k)) -> (kormány-, hajtónyomaték).
        Leáll, ha az állapot nem véges, vagy |dőlés| > LEALLASI_SZOG; az okot az eredmény "indok" kulcsa adja."""
        n = int(round(T / h))
        t = np.arange(n + 1) * h
        X = np.zeros((n + 1, len(x0)))
        X[0] = x0

        def kesleltetett(tq, k):
            if tq < 0.0:
                return mult
            f = tq / h
            j = min(int(f), k)
            if j >= k:
                return X[k, roll_angle_idx], X[k, roll_rate_idx]
            a = f - j
            return ((1 - a) * X[j, roll_angle_idx] + a * X[j + 1, roll_angle_idx],
                    (1 - a) * X[j, roll_rate_idx] + a * X[j + 1, roll_rate_idx])

        def f(ti, x, k):
            ms, md = nyomatek(ti, x, kesleltetett(ti - tau, k))
            return jobb_oldal(sim, ti, x, ms, md)

        ok, indok, vege = True, "végigfutott a végidőig", n
        for k in range(n):
            x = X[k]
            k1 = f(t[k], x, k)
            k2 = f(t[k] + h / 2, x + h / 2 * k1, k)
            k3 = f(t[k] + h / 2, x + h / 2 * k2, k)
            k4 = f(t[k] + h, x + h * k3, k)
            X[k + 1] = x + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
            if not np.all(np.isfinite(X[k + 1])):
                ok, indok, vege = False, "az állapot nem véges", k + 1
                break
            if abs(X[k + 1, roll_angle_idx]) > LEALLASI_SZOG:
                ok, indok, vege = False, f"|dőlés| > {LEALLASI_SZOG} rad (az RK4 leállási küszöbe)", k + 1
                break
        return dict(t=t[:vege + 1], X=X[:vege + 1], ok=ok, indok=indok)

    def felezes(fn, lo, hi, iteraciok):
        """A fn előjelváltásának helye [lo, hi]-ben bisekcióval (fn(lo) és fn(hi) ellentétes előjelű)."""
        flo = np.sign(fn(lo))
        for _ in range(iteraciok):
            mid = 0.5 * (lo + hi)
            if np.sign(fn(mid)) == flo:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi)

# %% [Dok. 4.1] 13. Szabályozatlan roller: az önstabil sebességtartomány határai (AVEC 2026 cikk), időszimulációval
# A szabályozatlan roller egyenes menetét előre haladva a cikk szerint (4,0; 5,7) m/s között önstabil: 4,0 m/s alatt a weave módus
# instabil, 5,7 m/s fölött a capsize módus. A két határt időszimulációval keressük: adott v sebességnél kis zavarás után a dőlés-kormányzás
# állapot normájának burkolóját két egymást követő időablakban vetjük össze. A növekedési ráta sigma = ln(A2/A1)/W; sigma < 0: a zavarás
# lecseng (stabil), sigma > 0: nő (instabil). Először durva sebességpásztázás (az előjelváltások helye), majd bisekció.
# A sebességet a hátsó kerék szögsebessége adja (Moore-konvenció: előre gördüléskor negatív): SEBESSEG = "allando": kényszer (a cikk modellje), "szabad": csak a kezdeti érték.
if MODE == "onstabil" and HATAR_KERESES:
    def novekedesi_rata(sim, v, W=20.0, t1=10.0, zavaras=1e-4):
        """Időszimuláció v sebességnél, kis kezdeti dőlési sebességgel (zavaras). Adaptív DOP853 megoldó, szigorú toleranciával
        (nincs késleltetés, a pálya sima, így nincs az IDA-féle gond). A normák burkolója a [t1, t1+W) és [t1+W, t1+2W) ablakban:
        sigma = ln(A2/A1)/W. Ha az amplitúdó eléri a 0,3-at (nemlineáris kidőlés), a roller instabil: +inf; ha a zavarás
        a numerikus zaj alá cseng, stabil: -inf."""
        x0 = kezdoallapot(sim, v, zavaras)
        T = t1 + 2 * W
        norma = lambda x: np.linalg.norm(x[dinamika_idx])
        kidolt = lambda t, x: norma(x) - 0.3
        kidolt.terminal = True
        sol = solve_ivp(sim.eval_rhs, (0.0, T), x0, method="DOP853", rtol=1e-10, atol=1e-14,
                        t_eval=np.arange(0.0, T + 1e-9, 0.05), events=kidolt)
        if sol.status == 1 or sol.t[-1] < T - 1e-6:
            return np.inf
        N = np.linalg.norm(sol.y[dinamika_idx], axis=0)
        A1 = N[(sol.t >= t1) & (sol.t < t1 + W)].max()
        A2 = N[sol.t >= t1 + W].max()
        return -np.inf if A2 < 1e-12 else float(np.log(A2 / A1) / W)

    EREDMENY = {}
    v_racs = np.round(np.arange(0.5, V_MAX + 1e-9, 0.25), 3)
    for halmaz in SETS:
        print(f"\n--- {PARAM_CIMKE[halmaz]} ---")
        sim = uj_szimulator(BIKE_PARAMS[halmaz])
        sigma = lambda v, sim=sim: novekedesi_rata(sim, v)
        # 1) durva pásztázás a sebesség mentén
        SIG = np.array([sigma(v) for v in v_racs])
        stabil = SIG < 0
        # 2) a határok: az előjelváltások helye, majd finomítás bisekcióval (14 lépés, kb. 1e-5 m/s felbontás)
        hatarok = {}
        for k in range(len(v_racs) - 1):
            if not stabil[k] and stabil[k + 1] and "weave" not in hatarok:
                hatarok["weave"] = felezes(sigma, v_racs[k], v_racs[k + 1], 14)       # instabil -> stabil
            elif stabil[k] and not stabil[k + 1] and "weave" in hatarok and "capsize" not in hatarok:
                hatarok["capsize"] = felezes(sigma, v_racs[k], v_racs[k + 1], 14)     # stabil -> instabil
        for nev, vh in hatarok.items():
            print(f"  {nev:8s}: {vh:.4f} m/s")
        EREDMENY[halmaz] = dict(hatarok=hatarok, SIG=SIG)

    # ábra: a növekedési ráta a sebesség függvényében (a nulla alatt stabil); a határok a konzolon és az .npz fájlban találhatók
    np.savez(OUT_DIR / f"onstabil_hatarok_{SEBESSEG}.npz", v=v_racs,
             **{f"sigma_{h}": EREDMENY[h]["SIG"] for h in SETS}, **{f"{h}_{n}": vh for h in SETS for n, vh in EREDMENY[h]["hatarok"].items()})
    if ABRAK:
        fig4, ax4 = plt.subplots(figsize=(9, 4.5))
        for halmaz, szin in zip(SETS, ("tab:blue", "tab:orange")):
            SIG = EREDMENY[halmaz]["SIG"]
            ax4.plot(v_racs, np.clip(SIG, -0.5, 0.5), "o-", ms=3, color=szin, label=PARAM_CIMKE[halmaz])
        ax4.axhline(0, color="k", lw=0.8)
        ax4.set_ylim(-0.5, 0.5); ax4.grid(alpha=0.3)
        ax4.set_xlabel("$v$ [m/s]")
        ax4.set_ylabel("$\\sigma$ [1/s]")
        ax4.legend(fontsize=8, loc="lower right")
        fig4.tight_layout(); abra_ment(fig4, "onstabil_hatarok.png", 130)
        plt.show()

    # összegzés
    print("\n=========================================================================================")
    print("A SZABÁLYOZATLAN ROLLER ÖNSTABIL SEBESSÉGTARTOMÁNYA (egyenes menet, időszimulációval keresve)")
    print("  AVEC 2026 cikk:  instabil -> stabil (weave) ~ 4,0 m/s,  stabil -> instabil (capsize) ~ 5,7 m/s")
    print(f"  {'paraméterkészlet':28s} {'weave [m/s]':>12s} {'capsize [m/s]':>14s}")
    for halmaz in SETS:
        h = EREDMENY[halmaz]["hatarok"]
        print(f"  {PARAM_CIMKE[halmaz]:28s} {h.get('weave', float('nan')):12.3f} {h.get('capsize', float('nan')):14.3f}")
    print("=========================================================================================")

# %% [Dok. 4.2, 5.3] 14. Növekedési ráta a sebesség függvényében (MODE = "novekedes")
# VIZSGALAT = "szabalyozott": a szabályozott roller sigma(v) 0,25–15 m/s (4.2);
# "szabalyozott_kis": ugyanez a stabil tartomány kezdete alatt, 0–0,6 m/s (5.3; GAINS_VALASZTAS = "erositeskeszlet1": Horváth nulla sebességű erősítéseivel).
# Kis kezdeti dőlési sebesség után a dőlés és a kormányzás állapotainak N = sqrt(phi^2 + delta^2 + phi'^2 + delta'^2) normájának logaritmusára
# egyenest illesztünk; a meredekség a növekedési ráta sigma [1/s] (sigma < 0: a zavarás lecseng). A szabályozott roller: RK4, h = 0,5 ms, 8 s,
# phi'0 = 1e-4 rad/s, t >= 1 s, csak a lineáris szakaszon (N < N_LINEARIS = 0,03); a szabályozatlan: lásd 13. cella (DOP853, ablakos burkoló).
# Az N < 0,03 korlát azért kell, mert kis sebességnél a gyorsan növő zavarás nemlineárissá válik és N beáll (az állandó sebességű modellben
# egy meredek szakasz után ellaposodik), a lapos szakasz beillesztése a sigma-t aláértékelné.
if MODE == "novekedes":
    assert VIZSGALAT in ("szabalyozott", "szabalyozott_kis"), "VIZSGALAT: 'szabalyozott' vagy 'szabalyozott_kis'"
    assert GAINS_VALASZTAS in ERESITES, "GAINS_VALASZTAS: 'erositeskeszlet1', 'erositeskeszlet2' vagy 'erositeskeszlet3'"
    ALAP_V = {"szabalyozott": [0.25, 0.4, 0.5, 0.6, 0.8, 1, 1.5, 2, 3, 5, 8, 10, 12, 15],
              "szabalyozott_kis": [0, 0.1, 0.2, 0.3, 0.4, 0.45, 0.5, 0.55, 0.57, 0.58, 0.6] if GAINS_VALASZTAS == "erositeskeszlet2" else [0, 0.02, 0.045, 0.05]}
    v_lista = V_LISTA or ALAP_V[VIZSGALAT]

    N_LINEARIS = 0.03             # a lineáris szakasz felső határa: az illesztés csak addig tart, amíg N ezalatt van (utána a nemlinearitás miatt a görbe ellaposodik)

    def novekedesi_rata_szabalyozott(sim, v, c, tau, h=5e-4, T=8.0, zavaras=1e-4):
        """sigma [1/s] a szabályozott rollerre: a ln N(t) egyenesének meredeksége t >= 1 s-tól, a lineáris szakaszon (N < N_LINEARIS; leállásnál a vége előtti 0,2 s-ig).
        Ha így kevesebb mint 0,5 s marad (gyors növekedés), az illesztés 0,3 s-tól indul."""
        fut = rk4_futas(sim, kezdoallapot(sim, v, zavaras), haladasi_szabalyozo(c), T, h, tau)
        t, N = fut["t"], np.linalg.norm(fut["X"][:, dinamika_idx], axis=1)
        t_vege = t[-1] - (0.0 if fut["ok"] else 0.2)
        m = (t >= 1.0) & (t <= t_vege) & (N > 1e-15) & (N < N_LINEARIS)
        if m.sum() < 1000:                                   # gyors növekedés vagy lecsengés: korábbról kezdjük
            m = (t >= 0.3) & (t <= t_vege) & (N > 1e-15) & (N < N_LINEARIS)
        if m.sum() < 50:
            return float("nan"), fut
        return float(np.polyfit(t[m], np.log(N[m]), 1)[0]), fut

    NOVEKEDES = {}
    for halmaz in SETS:
        sim = uj_szimulator(BIKE_PARAMS[halmaz])
        print(f"\n--- {VIZSGALAT}, {PARAM_CIMKE[halmaz]} ---")
        sor = []
        c = ERESITES[GAINS_VALASZTAS]
        for v in v_lista:
            sigma, fut = novekedesi_rata_szabalyozott(sim, v, c, TAU_CIKK)
            sor.append((v, sigma, fut["t"][-1], fut["indok"]))
            print(f"  v = {v:5.3f} m/s: sigma = {sigma:+.3f} 1/s | a futás vége: {fut['t'][-1]:.2f} s, {fut['indok']}")
        vv, ss = [s[0] for s in sor], [s[1] for s in sor]
        if ABRAK:
            fig5, ax5 = plt.subplots(figsize=(9, 4.2))
            ax5.plot(vv, ss, "o-", ms=3); ax5.axhline(0, color="k", lw=0.8); ax5.grid(alpha=0.3)
            ax5.set_xlabel("$v$ [m/s]"); ax5.set_ylabel("$" + chr(92) + "sigma$ [1/s]")
            fig5.tight_layout(); abra_ment(fig5, f"novekedes_{VIZSGALAT}_{halmaz}_{GAINS_VALASZTAS}.png", 120)
        NOVEKEDES[halmaz] = sor
        np.savez(OUT_DIR / f"novekedes_{VIZSGALAT}_{SEBESSEG}_{halmaz}_{GAINS_VALASZTAS}.npz", v=[s[0] for s in sor], sigma=[s[1] for s in sor],
                     vege=[s[2] for s in sor])
    plt.show()

# %% [Dok. 5.1–5.3] 15. A vonzási tartomány feltérképezése haladáskor (MODE = "vonzas")
# Adott v sebességnél a kritikus kezdeti dőlési sebesség phi'0*(v): az a legnagyobb zavarás, amelyből a roller még visszaáll (a kezdeti dőlésszög nulla).
# Keresés: a zavarást szorzóval növeljük az első instabil értékig, majd bisekció. Egy futás stabil, ha végigér T-ig (nem lépi át az 1,45 rad-ot),
# ÉS a stabilitási feltétel teljesül:
#   "max5":   az utolsó 5 s dőlés-kormányszög amplitúdó-maximuma a teljes futás maximumának 5 %-a alatt van (szabályozott roller);
#   "burkolo": az utolsó 5 s maximuma kisebb, mint a 15–20 s-mal korábbi 5 s-é (szabályozatlan roller: a zavarás burkolója csökken).
# VIZSGALAT: "szabalyozott" (a szabályozó csak a kormányt nyomja; a roller sebességét a SEBESSEG beállítás adja: "allando" = a cikk modellje),
#            "szabalyozott_kis" (kis sebességnél, hosszabb futással; GAINS_VALASZTAS = "erositeskeszlet1": Horváth nulla sebességű erősítéseivel),
#            "szabalyozatlan" (nincs nyomaték; csak az önstabil tartományban értelmes).
if MODE == "vonzas":
    VONZAS = {   # vizsgálat: dict(T [s], h [s], szabályozó, kritérium, szorzó, alap sebességek)
        "szabalyozott": dict(T=30.0, h=1e-3, szab=True, krit="max5", szorzo=2.0, v=[1.0, 4.8]),                 # dokumentáció: 0,7–10 m/s
        "szabalyozott_kis": dict(T=30.0, h=1e-3, szab=True, krit="max5", szorzo=2.0, v=[0.7]),                # dokumentáció: 0,6–1 m/s; Horváth: 0–0,045 m/s
        "szabalyozatlan": dict(T=60.0, h=5e-3, szab=False, krit="burkolo", szorzo=2.0, v=[4.8]),              # dokumentáció: 4,02–7,55 m/s (finom pontok: T = 100 s)
    }
    assert VIZSGALAT in VONZAS, "VIZSGALAT: " + ", ".join(f"'{k}'" for k in VONZAS)
    assert GAINS_VALASZTAS in ERESITES, "GAINS_VALASZTAS: 'erositeskeszlet1', 'erositeskeszlet2' vagy 'erositeskeszlet3'"
    P = dict(VONZAS[VIZSGALAT])
    if V_LISTA:
        P["v"] = V_LISTA
    elif VIZSGALAT == "szabalyozott_kis" and GAINS_VALASZTAS == "erositeskeszlet1":
        P["v"] = [0.02]
    P["T"] = T_VONZAS or P["T"]
    P["h"] = H_VONZAS or P["h"]

    def nyomatek_keszito(p):
        """A nyomatéktörvény egy futáshoz: szabályozott roller (kormánynyomaték) vagy szabályozatlan."""
        return haladasi_szabalyozo(ERESITES[GAINS_VALASZTAS]) if p["szab"] else szabalyozatlan

    def stabil_e(fut, kriterium):
        """A futás stabil-e: végigért, és a zavarás lecsengett (a két kritérium leírása fent)."""
        if not fut["ok"]:
            return False
        t = fut["t"]
        amp = np.maximum(np.abs(fut["X"][:, roll_angle_idx]), np.abs(fut["X"][:, steer_angle_idx]))
        utolso = amp[t > t[-1] - 5.0].max()
        if kriterium == "max5":
            return bool(utolso < 0.05 * amp.max())
        return bool(utolso < amp[(t > t[-1] - 20.0) & (t <= t[-1] - 15.0)].max())

    def vonzasi_hatar(sim, v, p, pd0, felezes_lepes=10, pd_max=400.0):
        """phi'0*(v): geometriai növelés (pd0-tól, p["szorzo"]-szoros lépésekkel), majd bisekció. Visszaad: dict(lo, hi, csucs, indok)."""
        c = ERESITES[GAINS_VALASZTAS]

        def probalkozas(pd):
            x0 = kezdoallapot(sim, v, pd)
            nyom = nyomatek_keszito(p)
            fut = rk4_futas(sim, x0, nyom, p["T"], p["h"], TAU_CIKK if p["szab"] else 0.0)
            return stabil_e(fut, p["krit"]), fut

        lo = hi = csucs = None
        fut_hi = None
        pd = pd0
        while pd < pd_max:
            s, fut = probalkozas(pd)
            if s:
                lo, csucs = pd, float(np.abs(fut["X"][:, roll_angle_idx]).max())
                pd *= p["szorzo"]
            else:
                hi, fut_hi = pd, fut
                break
        if lo is None or hi is None:
            return dict(lo=lo, hi=hi, csucs=csucs, indok="nincs átmenet a vizsgált tartományban")
        for _ in range(felezes_lepes):
            mid = 0.5 * (lo + hi)
            s, fut = probalkozas(mid)
            if s:
                lo, csucs = mid, float(np.abs(fut["X"][:, roll_angle_idx]).max())
            else:
                hi, fut_hi = mid, fut
        indok = fut_hi["indok"] if not fut_hi["ok"] else "végigért, de a zavarás nem cseng le (a stabilitási feltétel nem teljesül)"
        return dict(lo=lo, hi=hi, csucs=csucs, indok=indok)

    FELEZES = FELEZES_LEPES or 10
    VONZAS_EREDMENY = {}
    for halmaz in SETS:
        sim = uj_szimulator(BIKE_PARAMS[halmaz])
        print(f"\n--- {VIZSGALAT}, {PARAM_CIMKE[halmaz]}, sebesség: {MODEL}, T = {P['T']:g} s, h = {P['h']:g} s ---")
        sor = []
        for v in P["v"]:
            t0 = time.time()
            pd0 = 0.0005 if (VIZSGALAT == "szabalyozott_kis" and GAINS_VALASZTAS in ("erositeskeszlet1", "erositeskeszlet3")) else (0.01 if not P["szab"] else max(0.05, 0.5 * v))
            r = vonzasi_hatar(sim, v, P, pd0, felezes_lepes=FELEZES)
            sor.append((v, r))
            if r["hi"] is None or r["lo"] is None:
                print(f"  v = {v:5.2f} m/s: {r['indok']} (lo = {r['lo']}, hi = {r['hi']})")
            else:
                print(f"  v = {v:5.2f} m/s: phi'0* = {0.5 * (r['lo'] + r['hi']):.4f} rad/s | csúcsdőlés a határnál: {np.degrees(r['csucs']):.1f}° | "
                      f"az instabil futás vége: {r['indok']} | {time.time() - t0:.0f} s")
        VONZAS_EREDMENY[halmaz] = sor

    if ABRAK:
        fig6, ax6 = plt.subplots(figsize=(8, 4.5))
        for halmaz, szin in zip(SETS, ("tab:blue", "tab:orange")):
            pontok = [(v, 0.5 * (r["lo"] + r["hi"])) for v, r in VONZAS_EREDMENY[halmaz] if r["lo"] is not None and r["hi"] is not None]
            if pontok:
                ax6.plot(*zip(*pontok), "o-", color=szin, label=PARAM_CIMKE[halmaz])
        ax6.set_xlabel("előre haladási sebesség v [m/s]"); ax6.set_ylabel("kritikus kezdeti dőlési sebesség φ̇₀* [rad/s]")
        ax6.set_title(f"Vonzási tartomány: {VIZSGALAT} ({'állandó sebességgel' if MODEL == 'allando' else 'szabadon gördülve'})", fontsize=10); ax6.grid(alpha=0.3); ax6.legend(fontsize=8)
        fig6.tight_layout(); abra_ment(fig6, f"vonzas_{VIZSGALAT}_{SEBESSEG}.png", 130)
        plt.show()


# %% [Dok. 3.5.1] 16. A linearizált dinamika összevetése: zárt hurkú sajátértékek τ = 0-nál (MODE = "kormanyzas")
# Horváth redukált modelljében az első kerék nem forog. Ez a SymBRiM-modellben egy további kinematikai kényszer (u7 = 0, a 4. cella
# rendszer_epit függvényének "rogzitett" ága), így csak a dőlés- és a kormánysebesség független. A sajátértékek a nemlineáris
# mozgásegyenlet numerikus Jacobi-mátrixából adódnak az egyenesen álló, nyugvó helyzetben.
if MODE == "kormanyzas":
    system_lin = rendszer_epit("rogzitett")
    sim_lin = Simulator(system_lin)
    sim_lin.constants = constants_def
    q_lin, u_lin = list(system_lin.q), list(system_lin.u)
    # egyenesen álló, nyugvó roller: minden nulla, kivéve a bólintást, amelynek pontos értékét a kényszerből az initialize() számolja
    sim_lin.initial_conditions = {s: 0.0 for s in q_lin + u_lin}
    sim_lin.initial_conditions[bicycle_def.q[4]] = LAM                  # kezdőbecslés
    i_phi, i_delta = q_lin.index(bicycle_def.q[3]), q_lin.index(bicycle_def.q[6])
    i_dphi, i_ddelta = len(q_lin) + u_lin.index(bicycle_def.u[3]), len(q_lin) + u_lin.index(bicycle_def.u[6])

    def kormanynyomatek_lin(t, x):                                      # a 7. cella szabályozója késleltetés nélkül (τ = 0)
        delta_des = KORMANYZAS["Kp_phi"] * x[i_phi] + KORMANYZAS["Kd_phi"] * x[i_dphi]
        return -KORMANYZAS["Kp_delta"] * (x[i_delta] - delta_des) - KORMANYZAS["Kd_delta"] * x[i_ddelta]

    sim_lin.inputs = {steer_torque: kormanynyomatek_lin}
    sim_lin.initialize()

    # SymBRiM: x' = f(x) Jacobi-mátrixa központi differenciával (minden állapotváltozót külön térítünk ki)
    x_egyens = np.array([sim_lin.initial_conditions[s] for s in q_lin + u_lin], dtype=float)
    f_lin = lambda x: np.array(sim_lin.eval_rhs(0.0, x), dtype=float).copy()
    EPS = 1e-6
    jacobi = np.column_stack([(f_lin(x_egyens + EPS * e) - f_lin(x_egyens - EPS * e)) / (2 * EPS) for e in np.eye(len(x_egyens))])
    ev_symbrim = np.linalg.eigvals(jacobi)
    ev_symbrim = ev_symbrim[np.abs(ev_symbrim) > 1e-2]                  # a nulla sajátértékek (pozíciók, kényszerek) elhagyása

    # Horváth: M x'' + K x = [0, Ms], x = [phi, delta] a B.4 függelék mátrixaival, az ő előjeleivel;
    # Ms = -Kp_delta (delta - delta_des) - Kd_delta delta', delta_des = -Kp_phi phi - Kd_phi phi'   (3.50)-(3.51)
    M_H = np.array([[1.80613, 0.0350729], [0.0350729, 0.111656]])
    K_H = np.array([[-38.79, 3.01123], [3.01123, -0.738676]])
    kpf, kdf, kpd, kdd = (KORMANYZAS[k] for k in ("Kp_phi", "Kd_phi", "Kp_delta", "Kd_delta"))
    C_zart = np.array([[0.0, 0.0], [kpd * kdf, kdd]])                   # a szabályozó csillapító tagjai
    K_zart = K_H + np.array([[0.0, 0.0], [kpd * kpf, kpd]])             # merevség a szabályozóval együtt
    A_H = np.block([[np.zeros((2, 2)), np.eye(2)], [-np.linalg.solve(M_H, K_zart), -np.linalg.solve(M_H, C_zart)]])
    ev_horvath = np.linalg.eigvals(A_H)

    felso = lambda ev: sorted((s for s in ev if s.imag > 0), key=lambda s: s.real)      # a komplex párok egyik tagja
    print(f"\nZárt hurkú sajátértékek, tau = 0 (SymBRiM: {len(ev_symbrim)} db, Horváth: {len(ev_horvath)} db):")
    for h, s in zip(felso(ev_horvath), felso(ev_symbrim)):
        print(f"  Horváth: {h.real:.4f} ± {h.imag:.4f}i    SymBRiM: {s.real:.4f} ± {s.imag:.4f}i    eltérés: {abs(h - s):.4f}")
