"""JLCPCB assembly BOM and placement (CPL) files from the KiCad board.

Run with KiCad's own Python, from this folder:
    /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 \
        jlcpcb_bom_cpl.py ../kicad/fmcw_radar.kicad_pcb fmcw_radar

Positions are relative to the board's drill/place origin (its lower-left corner) with y up, the same origin the
Gerbers and drill files use.

JLCPCB places each part with its own footprint from the EasyEDA library, centred on Mid X/Mid Y and turned by
Rotation. Its rules, worked out from EasyEDA's footprints and confirmed in JLCPCB's placement preview on 2026-12-17:
  top side:     Rotation = KiCad rotation + offset
  bottom side:  Rotation = 180 - KiCad rotation + offset
where "offset" is how far JLCPCB's footprint is turned from KiCad's at 0 degrees (ROT_OFFSET below; 0 for
everything not listed, which includes all two-terminal parts). Where JLCPCB's footprint origin is not at the same
spot as KiCad's, CENTRE_OFFSET moves Mid X/Mid Y to it (in the footprint's own frame, mm, y down).
J2 (XYECONN C51940124) has no EasyEDA footprint yet, so JLCPCB places it by hand: confirm it in the preview.

Footprints marked "Exclude from BOM" or "Exclude from position files" are left out of both files. That covers the
test points, fiducials and holes, and J5/J6, the wire pads for the two PMW3360 sensor breakouts.
"""
import csv
import math
import re
import sys

import pcbnew

board = pcbnew.LoadBoard(sys.argv[1])
out = sys.argv[2]
origin = board.GetDesignSettings().GetAuxOrigin()


ROT_OFFSET = {
    'SOT-23-6': 270,                                   # U1: EasyEDA has pins 1-3 along the bottom, KiCad down the left
    'TI_DLH0010A_WSON-10_2.2x2mm': 270,                # U2
    'SOT-563': 180,                                    # U4
    'LQFP-100_14x14mm_P0.5mm': 270,                    # U5
    'Infineon_PG-VF2BGA-40-1': 90,                     # U6
    'PinHeader_2x05_P1.27mm_Vertical_SMD': 270,        # J3
    'PinSocket_1x14_P2.54mm_Vertical': 270,            # J4
}
CENTRE_OFFSET = {
    'Infineon_PG-VF2BGA-40-1': (0.17, 0.17),           # centre of the ball array (KiCad's origin is 0.17 mm off it)
    'PinSocket_1x14_P2.54mm_Vertical': (0.0, 16.51),   # middle of the socket (KiCad's origin is pin 1)
    'USB_C_Receptacle_HRO_TYPE-C-31-M-12': (0.0, -1.575),
    'SW_SPDT_Shouhan_MSK12C02': (0.0, -0.25),
    'TI_DLA0010A_VSON-10_2x3mm': (-0.07, 0.0),
}


def mid_and_rotation(fp):
    """JLCPCB's Mid X/Mid Y (mm, from the place origin, y up) and Rotation for a footprint"""
    name = fp.GetFPIDAsString().split(':')[-1]
    rot = fp.GetOrientationDegrees() % 360
    bottom = fp.IsFlipped()
    dx, dy = CENTRE_OFFSET.get(name, (0.0, 0.0))
    if bottom:
        dy = -dy                                       # KiCad mirrors a bottom-side footprint top to bottom
    a = math.radians(rot)                              # KiCad turns counter-clockwise on screen (y down)
    ox, oy = dx * math.cos(a) + dy * math.sin(a), -dx * math.sin(a) + dy * math.cos(a)
    pos = fp.GetPosition()
    x = pcbnew.ToMM(pos.x - origin.x) + ox
    y = pcbnew.ToMM(origin.y - pos.y) - oy
    jlc = (180 - rot if bottom else rot) + ROT_OFFSET.get(name, 0)
    return x, y, 'Bottom' if bottom else 'Top', jlc % 360


def sort_key(fp):
    m = re.match(r'([A-Z]+)(\d+)$', fp.GetReference())
    return (m.group(1), int(m.group(2))) if m else (fp.GetReference(), 0)


groups = {}
placements = []
for fp in sorted(board.GetFootprints(), key=sort_key):
    if fp.IsExcludedFromBOM() or fp.IsExcludedFromPosFiles():
        continue
    ref = fp.GetReference()
    lcsc = fp.GetFieldText('LCSC') if fp.HasField('LCSC') else ''
    footprint = fp.GetFPIDAsString().split(':')[-1]
    groups.setdefault((fp.GetValue(), footprint, lcsc), []).append(ref)
    x, y, side, rot = mid_and_rotation(fp)
    placements.append([ref, '%.4fmm' % x, '%.4fmm' % y, side, '%.1f' % rot])

with open(out + '_bom_jlcpcb.csv', 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['Comment', 'Designator', 'Footprint', 'LCSC Part #'])
    for (value, footprint, lcsc), refs in groups.items():
        w.writerow([value, ','.join(refs), footprint, lcsc])

with open(out + '_cpl_jlcpcb.csv', 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
    w.writerows(placements)

missing = [r for (v, f, l), refs in groups.items() if not l for r in refs]
print('BOM lines', len(groups), 'placements', len(placements), 'missing LCSC', missing)
