"""UC footprints for the battery board, from manufacturer land patterns. Run: python3 tools/schgen/mkfp.py -> lib/footprints/UC.pretty/"""
import os
import uuid

from sexpr import Q, dump

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, "..", "..", "lib", "footprints", "UC.pretty"))


def U():
    return ["uuid", Q(str(uuid.uuid4()))]


def txt_prop(name, val, x, y, layer, hide=False, size=1.0):
    p = ["property", Q(name), Q(val), ["at", x, y, 0], ["layer", Q(layer)]]
    if hide:
        p.append(["hide", "yes"])
    p += [U(), ["effects", ["font", ["size", size, size], ["thickness", 0.15]]]]
    return p


def line(x1, y1, x2, y2, layer, w):
    return ["fp_line", ["start", x1, y1], ["end", x2, y2], ["stroke", ["width", w], ["type", "solid"]],
            ["layer", Q(layer)], U()]


def rect(x1, y1, x2, y2, layer, w):
    return ["fp_rect", ["start", x1, y1], ["end", x2, y2], ["stroke", ["width", w], ["type", "solid"]],
            ["fill", "no"], ["layer", Q(layer)], U()]


def smd(num, x, y, w, h, layers=("F.Cu", "F.Mask", "F.Paste"), rr=0.25, shape="roundrect"):
    p = ["pad", Q(num), "smd", shape, ["at", round(x, 4), round(y, 4)], ["size", w, h],
         ["layers"] + [Q(l) for l in layers]]
    if shape == "roundrect":
        p.append(["roundrect_rratio", rr])
    p.append(U())
    return p


def tht(num, x, y, size, drill, shape="circle"):
    return ["pad", Q(num), "thru_hole", shape, ["at", round(x, 4), round(y, 4)], ["size", size, size],
            ["drill", drill], ["layers", Q("*.Cu"), Q("*.Mask")], ["remove_unused_layers", "no"], U()]


def footprint(name, descr, tags, items, attr="smd", ref_y=-3.5, val_y=3.5):
    fp = ["footprint", Q(name), ["version", 20241229], ["generator", Q("uc_mkfp")], ["generator_version", Q("1.0")],
          ["layer", Q("F.Cu")], ["descr", Q(descr)], ["tags", Q(tags)],
          txt_prop("Reference", "REF**", 0, ref_y, "F.SilkS"),
          txt_prop("Value", name, 0, val_y, "F.Fab"),
          txt_prop("Footprint", "", 0, 0, "F.Fab", hide=True),
          txt_prop("Datasheet", "", 0, 0, "F.Fab", hide=True),
          txt_prop("Description", "", 0, 0, "F.Fab", hide=True),
          ["attr", attr]]
    fp += items
    fp.append(["fp_text", "user", Q("${REFERENCE}"), ["at", 0, 0, 0], ["layer", Q("F.Fab")], U(),
               ["effects", ["font", ["size", 0.6, 0.6], ["thickness", 0.09]]]])
    fp.append(["embedded_fonts", "no"])
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name + ".kicad_mod")
    open(path, "w", encoding="utf-8").write(dump(fp) + "\n")
    return path


def npth(x, y, d):
    return ["pad", Q(""), "np_thru_hole", "circle", ["at", round(x, 4), round(y, 4)], ["size", d, d], ["drill", d],
            ["layers", Q("*.Cu"), Q("*.Mask")], U()]


def bq25185_dlh():
    """TI DLH0010A WSON-10 2.2 x 2.0 mm, 0.4 mm pitch (BQ25185 datasheet SLUSF65B, example land pattern and stencil)."""
    items = []
    for k in range(5):                       # pins 1-5 left, top to bottom
        items.append(smd(str(1 + k), -1.05, -0.8 + 0.4 * k, 0.5, 0.2, rr=0.25))
    for k in range(5):                       # pins 6-10 right, bottom to top
        items.append(smd(str(6 + k), 1.05, 0.8 - 0.4 * k, 0.5, 0.2, rr=0.25))
    items.append(smd("11", 0, 0, 0.9, 1.5, layers=("F.Cu", "F.Mask"), shape="rect"))
    items.append(smd("", 0, 0, 0.85, 1.38, layers=("F.Paste",), shape="rect"))   # TI stencil, 0.125 mm
    for y in (-0.5, 0.5):                    # TI example: 2 x 0.2 mm vias in the pad
        items.append(["pad", Q("11"), "thru_hole", "circle", ["at", 0, y], ["size", 0.4, 0.4], ["drill", 0.2],
                      ["layers", Q("*.Cu")], ["remove_unused_layers", "no"], U()])
    # body (fab) with pin-1 chamfer, silk top / bottom edges and pin-1 dot, courtyard
    items.append(line(-0.6, -1.0, 1.1, -1.0, "F.Fab", 0.1))
    items.append(line(1.1, -1.0, 1.1, 1.0, "F.Fab", 0.1))
    items.append(line(1.1, 1.0, -1.1, 1.0, "F.Fab", 0.1))
    items.append(line(-1.1, 1.0, -1.1, -0.5, "F.Fab", 0.1))
    items.append(line(-1.1, -0.5, -0.6, -1.0, "F.Fab", 0.1))
    items.append(line(-0.6, -1.11, 0.6, -1.11, "F.SilkS", 0.12))
    items.append(line(-0.6, 1.11, 0.6, 1.11, "F.SilkS", 0.12))
    items.append(line(-1.55, -1.25, -1.15, -1.25, "F.SilkS", 0.12))   # pin-1 mark
    items.append(rect(-1.55, -1.35, 1.55, 1.35, "F.CrtYd", 0.05))
    return footprint("TI_WSON-10-1EP_2.2x2mm_P0.4mm_EP0.9x1.5mm_DLH0010A",
                     "TI DLH0010A WSON-10 2.2 x 2.0 mm, 0.4 mm pitch, EP 0.9 x 1.5 mm (pad 11), land pattern, stencil and 2 vias "
                     "per TI SLUSF65B (BQ25185), https://www.ti.com/lit/ds/symlink/bq25185.pdf",
                     "WSON SON 10 DLH0010A BQ25185", items, ref_y=-2.2, val_y=2.2)


def holder_18650():
    """MYOUNG BH-18650-A5BJ001-2D, 1 x 18650 THT holder (drawing WD-CP-0336, PCB layout, bottom view mirrored to top)."""
    items = [["pad", Q("1"), "thru_hole", "roundrect", ["at", 0, 0], ["size", 4.0, 4.0], ["drill", 2.5],
              ["layers", Q("*.Cu"), Q("*.Mask")], ["remove_unused_layers", "no"], ["roundrect_rratio", 0.25], U()],
             tht("2", 72.3, 0, 4.0, 2.5)]
    for x in (8.4, 63.9):                    # 2 x 3 mm locating pegs, 55.5 mm apart
        items.append(npth(x, 0, 3.0))
    x0, x1, y0, y1 = 36.15 - 38.9, 36.15 + 38.9, -10.4, 10.4      # body 77.8 x 20.8
    items.append(rect(x0, y0, x1, y1, "F.Fab", 0.1))
    items.append(rect(x0 - 0.11, y0 - 0.11, x1 + 0.11, y1 + 0.11, "F.SilkS", 0.12))
    for sx, sgn in ((4.0, "+"), (68.3, "-")):
        items.append(["fp_text", "user", Q(sgn), ["at", sx, -4.0, 0], ["layer", Q("F.SilkS")], U(),
                      ["effects", ["font", ["size", 2.0, 2.0], ["thickness", 0.3]]]])
    items.append(rect(x0 - 0.5, y0 - 0.5, x1 + 0.5, y1 + 0.5, "F.CrtYd", 0.05))
    return footprint("BatteryHolder_MYOUNG_BH-18650-A5BJ001-2D_1x18650",
                     "MYOUNG BH-18650-A5BJ001-2D 1 x 18650 holder, THT, terminals 72.3 mm apart (2.5 mm holes), 2 x 3 mm pegs "
                     "55.5 mm apart, body 77.8 x 20.8 mm (drawing WD-CP-0336, LCSC C19184083); pad 1 = +. Check against a sample",
                     "battery holder 18650 MYOUNG", items, attr="through_hole", ref_y=-12.5, val_y=12.5)


if __name__ == "__main__":
    for f in (bq25185_dlh, holder_18650):
        print("wrote", f())
