"""Battery board, LoRa version - one schematic file, one board (battery/battery.kicad_sch), each function a framed, wired block.

BQ25185 power-path charger (DPPM) + DW01A / FS8205A cell protector + 18650 holder (owner, 2026-12-05:
"design the battery board with bq25185"; PRD D-51, 02_Specifications 3.3 LoRa exception).

Run:  python3 tools/schgen/battery.py <KiCad share/kicad/symbols dir>
      (python3 tools/schgen/mkfp.py first, for the UC footprints)
Regenerating overwrites the sheet: edit this generator, or take the sheet over in KiCad and stop regenerating.
"""
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE)

import mksym                                                         # noqa: E402
from schgen import Design                                            # noqa: E402
from symlib import SymLib                                            # noqa: E402
from draw import Block, G                                            # noqa: E402
from pack import make_page                                           # noqa: E402

LIBFILE = os.path.join(REPO, "lib", "symbols", "UC.kicad_sym")


# ---------------------------------------------------------------------- part specs (item numbers = bom/draft-bom.csv)
def S(lib, val, fp, mpn="", mfr="", alt="", notes="", dnp=False, in_bom=True):
    return {"lib": lib, "val": val, "fp": fp, "dnp": dnp, "in_bom": in_bom,
            "f": {"MPN": mpn, "Manufacturer": mfr, "MPN_Alt": alt, "Notes": notes}}


def R(val, mpn, notes=""):
    return S("Device:R", val, "Resistor_SMD:R_0603_1608Metric", mpn, "Yageo", notes=notes)


def C(val, size, mpn, mfr, notes=""):
    fp = {"0402": "Capacitor_SMD:C_0402_1005Metric", "0603": "Capacitor_SMD:C_0603_1608Metric",
          "0805": "Capacitor_SMD:C_0805_2012Metric"}[size]
    return S("Device:C", val, fp, mpn, mfr, notes=notes)


BQ = S("UC:BQ25185", "BQ25185DLHR", "UC:TI_WSON-10-1EP_2.2x2mm_P0.4mm_EP0.9x1.5mm_DLH0010A", "BQ25185DLHR",
       "Texas Instruments", notes="item 1; single source (no pin-compatible second source); WSON-10 0.4 mm pitch: "
       "hot air or reflow, not a soldering iron; LCSC C19725033")
DW01 = S("Battery_Management:DW01A", "DW01A", "Package_TO_SOT_SMD:SOT-23-6", "DW01A", "Fortune Semiconductor",
         alt="any DW01A (Fuman, PUOLOP): same pinout", notes="item 2; over-charge 4.3 V, over-discharge 2.4 V, 3 uA")
FET2 = S("UC:FS8205A", "FS8205A", "Package_SO:TSSOP-8_4.4x3mm_P0.65mm", "FS8205A", "Fortune Semiconductor",
         alt="any 8205A in TSSOP-8 with the same pinout (check)", notes="item 3; dual N-FET, common drain, 20 V, 25 mOhm")
HOLDER = S("Device:Battery_Cell", "18650 holder", "UC:BatteryHolder_MYOUNG_BH-18650-A5BJ001-2D_1x18650",
           "BH-18650-A5BJ001-2D", "MYOUNG", alt="Indian generic THT holder (unbranded, R23)",
           notes="item 4; LCSC C19184083; THT, Ni contacts, -10 to +100 C; the cell is item 17 (not on the PCB); "
                 "cable tie + foam pad hold it (item 15, R23)")
HEADER = S("Connector_Generic:Conn_02x04_Odd_Even", "LoRa SOCKET", "Connector_PinHeader_2.54mm:PinHeader_2x04_P2.54mm_Vertical",
           "TSW-104-07-G-D", "Samtec", alt="CJT 2 x 4 2.54 mm gold header (mates A2541HWV-2x4P), TBC",
           notes="item 5; on the bottom side, mates J5 on the LoRa; 02_Specifications 3.3 (LoRa pin map)")
NTC = S("Device:Thermistor_NTC", "10k B3435", "Resistor_SMD:R_0603_1608Metric", "NCP18XH103F03RB", "Murata",
        alt="TDK NTCG163JF103FT1", notes="item 6; 10 k, B25/85 = 3434-3435 K as TI requires; place under the cell, "
        "in contact with it")
TP = S("Connector:TestPoint", "TP", "TestPoint:TestPoint_Pad_D1.5mm", notes="pad only, no part", in_bom=False)
HOLE = S("Mechanical:MountingHole_Pad", "M3", "MountingHole:MountingHole_3.2mm_M3_Pad_Via",
         notes="standoff to the LoRa board (item 14)", in_bom=False)

C1U = C("1u", "0603", "CL10B105KA8NNNC", "Samsung", notes="item 11; 25 V X7R (TI: 25 V on IN and SYS)")
C10U = C("10u", "0805", "CL21A106KAYNNNE", "Samsung", notes="item 12; 25 V X5R, at the SYS pin (TI: 10 uF)")
C100N = C("100n", "0402", "GRM155R71C104KA88D", "Murata", notes="item 13")

# ---------------------------------------------------------------------- UC library: BQ25185 and FS8205A
BQ_PINS = {"1": ("SYS", "power_out"), "2": ("BAT", "power_in"), "3": ("~{STAT2}", "open_collector"),
           "4": ("~{CE}", "input"), "5": ("GND", "power_in"), "6": ("TS/MR", "passive"), "7": ("ILIM/VSET", "passive"),
           "8": ("ISET", "passive"), "9": ("~{STAT1}", "open_collector"), "10": ("IN", "power_in"), "11": ("EP", "passive")}
FET_PINS = {"1": ("D", "passive"), "2": ("S1", "passive"), "3": ("S1", "passive"), "4": ("G1", "input"),
            "5": ("G2", "input"), "6": ("S2", "passive"), "7": ("S2", "passive"), "8": ("D", "passive")}
mksym.merge([
    mksym.build("BQ25185", BQ_PINS, {
        "left": ["10", "4"],
        "right": ["1", None, None, None, None, None, "2", None, None, None],
        "top": [None, None, None, "9", None, None, "3"],
        "bottom": ["5", "11", None, "7", None, None, None, "8", None, None, "6"]},
        footprint="UC:TI_WSON-10-1EP_2.2x2mm_P0.4mm_EP0.9x1.5mm_DLH0010A",
        datasheet="https://www.ti.com/lit/ds/symlink/bq25185.pdf",
        desc="1-cell 1 A linear Li-ion charger with power path (DPPM), 18 V input, resistor-set ILIM / VBATREG / ICHG, "
             "NTC + manual-reset pin, 4 uA from the battery, WSON-10 2.2 x 2 mm (DLH); EP to GND",
        fields={"MPN": "BQ25185DLHR", "Manufacturer": "Texas Instruments"}),
    mksym.build("FS8205A", FET_PINS, {
        "left": ["2", "3"], "right": ["7", "6"],
        "top": [None, "4", None, "5", None], "bottom": [None, "1", None, "8", None]},
        ref="Q", footprint="Package_SO:TSSOP-8_4.4x3mm_P0.65mm",
        datasheet="https://www.lcsc.com/datasheet/lcsc_datasheet_1810011810_Fortune-Semicon-FS8205A_C32254.pdf",
        desc="Dual N-channel MOSFET, common drain (pins 1, 8), 20 V, 25 mOhm at 4.5 V, for 1-cell Li-ion protection; TSSOP-8",
        fields={"MPN": "FS8205A", "Manufacturer": "Fortune Semiconductor"})], LIBFILE)

SYMDIRS = sys.argv[1:] + [os.path.join(REPO, "lib", "symbols")]
D = Design("battery", SymLib(SYMDIRS), root_uuid="3c8e5a17-9b2d-4f61-a0c4-7e1b6d2f8a93")
D.repo_name = "UC-HW-Battery-Board"
D.date = "2026-12-05"


def conn_fields(b, c):
    """Reference above and value below the pin column of a connector (keeps them off the pin numbers)."""
    ys = [b.P(c, p["num"])[1] for p in c.pins()]
    c.field_at = {"Reference": (0, min(ys) - c.y - 3.81, None), "Value": (0, max(ys) - c.y + 3.81, None)}
    return c


# ====================================================================== connector to the LoRa
def connector(D):
    b = Block(D, "connector", "Plug to the LoRa battery socket (LoRa pin map, 02_Specifications 3.3)")
    j = conn_fields(b, b.add(HEADER, "J1", 30.48, 30.48))
    b.lab("VCHG", b.stub(j, "1", 3), "l")
    b.lab("VSYS", b.stub(j, "2", 3), "r")
    b.rail("GND", b.stub(j, "3", 2), "l")
    b.rail("GND", b.stub(j, "4", 2), "r")
    b.rail("GND", b.stub(j, "8", 2), "r")
    for p in ("5", "6", "7"):
        b.nc(j, p)
    for i in range(1, 5):
        h = b.add(HOLE, "H%d" % i, 7.62 + i * 10.16, 50.8)
        b.gnd(b.P(h, "1"))
    b.gnd((60.96, 50.8))
    b.flag((60.96, 50.8), "u")
    b.explain('HOW IT WORKS',
              'J1 (2 x 4 gold header, bottom side) plugs into the LoRa\'s battery socket J5; 4 M3 standoffs (H1-H4, two within 15 mm of J1).',
              'Pin 1 VCHG in: 4.68 V from the LoRa buck or USB, present only on external power. Pin 2 VSYS out: the charger\'s SYS',
              'output, which feeds the LoRa 3.3 V LDO. Pins 3 / 4 GND. Pin 8 BAT_DET_N tied to GND (board fitted).',
              'Pins 5-7 not used (the BQ25185 has no I2C).',
              'LoRa ONLY (silkscreen): on the standard socket of the other modules pins 1 / 2 are 5V_BAT, which would drive the',
              'host\'s 5 V rail into SYS and charge the cell around the charger. Keying against that is open (README).')
    return b.finish()


# ====================================================================== charger
def charger(D):
    b = Block(D, "charger", "Power-path charger BQ25185 (DPPM): VCHG -> SYS = VSYS, charges the cell; 4 uA from the cell")
    ux, uy = 101.6, 63.5
    u = b.add(BQ, "U1", ux, uy)
    u.field_at = {"Reference": (11.43, -16.51, "left"), "Value": (11.43, -19.05, "left")}
    # input
    pin = b.P(u, "IN")
    xl = pin[0] - 12 * G
    b.w(pin, (xl, pin[1]))
    b.lab("VCHG", (xl, pin[1]), "l")
    b.flag((xl + 2 * G, pin[1]), "u")
    b.shunt(C1U, "C1", (pin[0] - 7 * G, pin[1]))
    b.gnd(b.stub(u, "4", 2))
    # outputs: SYS and BAT
    ps, pb = b.P(u, "SYS"), b.P(u, "BAT")
    xr = ps[0] + 12 * G
    b.w(ps, (xr, ps[1]))
    b.lab("VSYS", (xr, ps[1]), "r")
    b.shunt(C10U, "C2", (ps[0] + 7 * G, ps[1]))
    b.w(pb, (xr, pb[1]))
    b.lab("VBAT", (xr, pb[1]), "r")
    b.shunt(C1U, "C3", (pb[0] + 7 * G, pb[1]))
    # programming resistors, NTC, ground
    b.shunt(R("130k", "RC0603FR-07130KL", notes="item 7; 1 %; ILIM 500 mA, VBATREG 4.1 V (TI table 6-1); "
              "18.0 k = 4.2 V option (RC0603FR-0718KL)"), "R1", b.P(u, "ILIM/VSET"))
    b.shunt(R("604", "RC0603FR-07604RL", notes="item 8; 1 %; ICHG = 300 AOhm / 604 Ohm = 497 mA"), "R2", b.P(u, "ISET"))
    ts = b.stub(u, "6", 2)
    n = b.w(ts, (ts[0] + 2 * G, ts[1]))
    b.shunt(NTC, "RT1", n)
    tp3 = b.w(n, (n[0] + 4 * G, n[1]))
    t3 = b.add_at(dict(TP, val="TS/MR"), "TP3", "1", tp3)
    t3.field_at = {"Reference": (2.54, -1.27, "left"), "Value": (2.54, 1.27, "left")}
    e5, e11 = b.stub(u, "5", 1), b.stub(u, "11", 1)
    b.w(e5, e11)
    b.gnd(e5)
    # status outputs to test pads
    for pinname, ref, val, dx, just in (("~{STAT1}", "TP1", "STAT1", -1.27, "right"), ("~{STAT2}", "TP2", "STAT2", 1.27, "left")):
        e = b.stub(u, pinname, 2)
        t = b.add_at(dict(TP, val=val), ref, "1", e)
        t.field_at = {"Reference": (dx, -5.08, just), "Value": (dx, -2.54, just)}
    b.explain('HOW IT WORKS (owner, 2026-12-05: "design the battery board with bq25185"; PRD D-51)',
              'VCHG (4.68 V, external power only) -> U1 IN. U1 feeds SYS first (VSYS = 4.5 V) and charges the cell with what is left',
              '(DPPM). Input limit 500 mA (USB default power), charge 497 mA (R2), 100 mA below 3.0 V, ends at 50 mA. R1 = 130 k sets',
              '4.1 V full charge: about 10 % less capacity than 4.2 V, much longer life for a cell held full for years (18.0 k = 4.2 V).',
              'No external power: SYS = the cell through the 115 mOhm battery FET; U1 draws 4 uA and cuts the cell off at 3.0 V.',
              'RT1 under the cell: charging only from about 0 to 60 C (TI fixed thresholds for a 10 k, B 3435 NTC).',
              'Safety timer 6 h: a timer fault stops charging until the power is cycled. CE tied low: charging always enabled.',
              'TP1 / TP2 (open drain): HH done, HL charging, LH fault (recovers), LL latched fault. No LED: the housing is closed.',
              'TP3: hold TS/MR to GND for 10 s with power on, then remove power -> factory mode: SYS off, 3.2 uA, for shipping with',
              'the cell fitted; external power wakes it. Heat: up to 0.8 W at the start of a charge; U1 cuts the current at 100 C.',
              'Layout: C1-C3 at their pins, copper under the EP. U1 is WSON-10 0.4 mm pitch: hot air or reflow for prototypes.')
    return b.finish()


# ====================================================================== cell and protector
def cell(D):
    b = Block(D, "cell", "18650 cell and second protection DW01A + FS8205A (independent of the charger, SAF-6)")
    ux, uy = 101.6, 40.64
    u = b.add(DW01, "U1", ux, uy)
    u.field_at = {"Reference": (-7.62, -6.35, "left"), "Value": (1.27, -6.35, "left")}
    q = b.add(FET2, "Q1", ux, uy + 20.32)
    q.field_at = {"Reference": (12.7, 3.81, "left"), "Value": (12.7, 6.35, "left")}
    xb, ytop = ux - 33.02, uy - 15.24
    bt = b.add_at(HOLDER, "BT1", "2", (xb, uy + 17.78))
    bt.field_at = {"Reference": (2.54, -2.54, "left"), "Value": (2.54, 0, "left")}
    # top line: cell + = VBAT
    xe = ux + 30.48
    b.w(b.P(bt, "1"), (xb, ytop), (xe, ytop))
    b.lab("VBAT", (xe, ytop), "r")
    b.flag((xb + 4 * G, ytop), "u")
    # DW01A supply filter: VBAT - R1 - VCC, C1 to the cell minus
    vcc = b.P(u, "VCC")
    xn = ux - 17.78
    node = b.w(vcc, (xn, vcc[1]))
    r1 = b.add_at(R("100", "RC0603FR-07100RL", notes="item 9; DW01A supply filter (datasheet values)"), "R1", "2", node)
    b.w(b.P(r1, "1"), (xn, ytop))
    c1 = b.add_at(C100N, "C1", "1", node)
    yn = uy + 17.78
    b.w(b.P(c1, "2"), (xn, yn))
    b.flag(b.w(node, (xn - 2 * G, node[1])), "u")
    # cell minus = BATN -> Q1 S1; DW01A GND on BATN
    b.w(b.P(bt, "2"), b.P(q, "2"))
    b.w(b.P(u, "GND"), b.P(q, "2"))
    b.w(b.P(q, "2"), b.P(q, "3"))
    xs = xb + 5 * G
    e = b.w((xs, yn), (xs, yn + 2 * G))
    b.lab("BATN", e, "d")
    b.flag(e, "r")
    # gates
    b.w(b.P(u, "OD"), b.P(q, "G1"))
    b.w(b.P(u, "OC"), b.P(q, "G2"))
    # Q1 S2 = system ground (P-); CS senses it through R2
    b.w(b.P(q, "7"), b.P(q, "6"))
    b.w(b.P(q, "7"), (xe, yn))
    b.gnd((xe, yn))
    _, cs = b.series(R("1k", "RC0603FR-071KL", notes="item 10; DW01A current-sense resistor (datasheet value)"), "R2",
                     b.P(u, "CS"), gap=G)
    b.w(cs, (cs[0], yn))
    b.nc(u, "TD")
    # common drain
    d1, d8 = b.stub(q, "1", 1), b.stub(q, "8", 1)
    b.w(d1, d8)
    b.explain('HOW IT WORKS',
              'BT1: 18650 holder; the cell (about 3,000 mAh, IEC 62133-2 / IS 16046-2) is user-replaceable (SAF-6) and is not on',
              'the PCB BOM. A cable tie through two PCB slots and a foam pad on the cover hold it (R23).',
              'U1 DW01A + Q1 FS8205A in the cell\'s minus lead (BATN -> GND): a second protection that does not depend on the',
              'charger (single fault, IEC 62368-1 Annex M): over-charge 4.3 V, over-discharge 2.4 V, over-current about 3 A, short.',
              'The charger acts first in normal use (4.1 V full, 3.0 V cut-off). R1 / C1 filter the DW01A supply; R2 is its CS resistor.',
              'Drain on the cell with no external power: DW01A 3 uA + charger 4 uA = about 7 uA (0.06 Ah a year),',
              'plus the LoRa\'s own sleep current through VSYS.')
    return b.finish()


# ====================================================================== page
blocks = [connector(D), charger(D), cell(D)]
OUT = os.path.join(REPO, "battery")
os.makedirs(OUT, exist_ok=True)
page, _ = make_page(D, "battery", "Battery board (LoRa) - BQ25185 power-path charger, DW01A protector, 18650 holder", blocks, 100, width=450)
refs, dup = D.write(OUT, page)
for f in glob.glob(os.path.join(OUT, "*.kicad_sch")):
    if os.path.basename(f) != "battery.kicad_sch":
        os.remove(f)
print("page (mm): %dx%d" % (page.page_w, page.page_h))
print("references:", len([r for r in refs if not r.startswith("#")]))
bad = {r: v for r, v in dup.items() if len({(p, u) for (_, p, u) in v}) != len(v)}
if bad:
    print("DUPLICATE REFERENCES:", sorted(bad)[:30])
