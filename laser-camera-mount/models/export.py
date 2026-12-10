"""Export print-ready STLs from build/LaserCameraMount.FCStd.

Each part is placed for the printer (Bed, BedH from Params): lowest point at
z=0, centred on the origin.
- Base: plate down, as modelled.
- Tubes and the coupler lie on their side, so the layers run along the mast
  and it is stiff in bending.
- Head: on its side (an X face down). Its profile is the same across X, so
  it prints with no supports; the socket's 45 deg taper makes that work.
- Joint coupon: lying on its side, like the tubes.
Writes the mount to stl/parts/ and the coupon to stl/tests/.
"""
import importlib
import sys
from pathlib import Path

from FreeCAD import Vector as V

LIB = str(Path(__file__).resolve().parents[1] / "lib")
if LIB in sys.path:
    sys.path.remove(LIB)
sys.path.insert(0, LIB)  # first, so these modules win over other projects'
import common
importlib.reload(common)
from common import STL_PARTS, STL_TESTS, place, size, write_stl

doc = common.open_model("LaserCameraMount")
val = {doc.Params.get(f"A{r}"): float(doc.Params.get(f"B{r}")) for r in range(1, 200)
       if doc.Params.getContents(f"A{r}")}
BED, BED_H = val["Bed"], val["BedH"]

ON_SIDE = (V(1, 0, 0), 90)       # the Z axis (mast) along the bed
X_DOWN = (V(0, 1, 0), 90)        # the head's -X face onto the bed
jobs = [
    ("Base", STL_PARTS, "base", ()),
    ("Tube", STL_PARTS, "tube_x2", (ON_SIDE,)),
    ("Coupler", STL_PARTS, "coupler", (ON_SIDE,)),
    ("Head", STL_PARTS, "head", (X_DOWN,)),
    ("JointCoupon", STL_TESTS, "joint_coupon", (ON_SIDE,)),
]
for name, folder, stem, turns in jobs:
    s = place(doc.getObject(name).Shape, *turns)
    path = folder / f"cammount_{stem}.stl"
    bb = write_stl(s, path, name, BED, BED_H)
    print(f"{name}: {size(bb)} -> {path.relative_to(common.PROJECT)}")
common.summary("export")
