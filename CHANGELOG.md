# Changelog

## Unreleased

- 2026-12-07: Component references numbered from 1 per board, per prefix, in block order (owner) - was block x 100. Connectivity unchanged (netlist compared before / after). Examples: J101 -> J1, U201 -> U1, U301 -> U2, Q301 -> Q1, BT301 -> BT1. Entries below keep the old numbers.
- 2026-12-05: LoRa battery board drafted (owner: "design the battery board with bq25185"; PRD D-51). One schematic `battery/battery.kicad_sch` from `tools/schgen/battery.py`, three blocks: plug to the LoRa socket (J101: 1 VCHG, 2 VSYS, 3 / 4 / 8 GND, 5-7 open; H101-H104), charger U201 BQ25185 (ILIM 500 mA and 4.1 V by R201 130 k, 497 mA charge by R202 604 R, NTC RT201 10 k B 3435 under the cell, STAT1 / STAT2 / TS-MR on test pads, CE low), cell BT301 in a MYOUNG holder with second protection U301 DW01A + Q301 FS8205A in the minus lead. 21 references; ERC 0 errors, 0 warnings; every net checked in the netlist. New UC symbols BQ25185 and FS8205A; new UC footprints for the BQ25185 (TI DLH0010A land pattern) and the MYOUNG BH-18650-A5BJ001-2D holder (`tools/schgen/mkfp.py`). Draft BOM and price snapshots added. Generator framework copied from the LoRa; `pack.py` now frames test points fully.
- 2026-11-24: repository created (skeleton).
