"""JLCPCB assembly BOM and placement (CPL) files from the KiCad board.

Run with KiCad's own Python, from this folder:
    /Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3 \
        jlcpcb_bom_cpl.py ../kicad/fmcw_radar.kicad_pcb fmcw_radar

Positions are relative to the board's drill/place origin (its lower-left corner) with y up, the same origin the
Gerbers and drill files use. Rotations are KiCad's: check them in JLCPCB's placement preview.

Footprints marked "Exclude from BOM" or "Exclude from position files" are left out of both files. That covers the
test points, fiducials and holes, and the two PMW3360 sensors (U11, U12), which are soldered by hand after delivery.
"""
import csv
import re
import sys

import pcbnew

board = pcbnew.LoadBoard(sys.argv[1])
out = sys.argv[2]
origin = board.GetDesignSettings().GetAuxOrigin()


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
    pos = fp.GetPosition()
    placements.append([ref,
                       '%.4fmm' % pcbnew.ToMM(pos.x - origin.x),
                       '%.4fmm' % pcbnew.ToMM(origin.y - pos.y),
                       'Bottom' if fp.IsFlipped() else 'Top',
                       '%.1f' % (fp.GetOrientationDegrees() % 360)])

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
