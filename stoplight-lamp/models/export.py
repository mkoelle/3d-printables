"""Export print-ready STLs from build/StoplightLamp.FCStd.

Each part is placed for the printer (Bed, BedH from Params): lowest point at
z=0, centred on the origin.
- Sections print front face down, so the front is flat and smooth and the
  posts and bosses grow straight up.
- Backplates print back face down, so the border band and the ESP32 rails
  grow up: change to yellow filament at the band's height.
- LED plates print with the strip channels facing up and the reflector
  tube growing up from them.
- Lenses and diffusers print front face down, the diffuser's rings on top.
- Lens doors stand on the door ring's back face, the visor growing up.
- The joint coupon prints front face down, like the sections.
Writes the lamp to stl/parts/ and the coupons to stl/tests/.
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

doc = common.open_model("StoplightLamp")
val = {doc.Params.get(f"A{r}"): float(doc.Params.get(f"B{r}")) for r in range(1, 200)
       if doc.Params.getContents(f"A{r}")}
BED, BED_H = val["Bed"], val["BedH"]

FRONT_DOWN = (V(1, 0, 0), 90)    # y=0 (front) onto the bed
BACK_DOWN = (V(1, 0, 0), -90)    # highest y (back) onto the bed
jobs = [
    ("SectionBottom", STL_PARTS, "section_bottom_green", (FRONT_DOWN,)),
    ("SectionMid", STL_PARTS, "section_mid_yellow", (FRONT_DOWN,)),
    ("SectionTop", STL_PARTS, "section_top_red", (FRONT_DOWN,)),
    ("BackplateBottom", STL_PARTS, "backplate_bottom", (BACK_DOWN,)),
    ("BackplateMid", STL_PARTS, "backplate_mid", (BACK_DOWN,)),
    ("BackplateTop", STL_PARTS, "backplate_top", (BACK_DOWN,)),
    ("LedPlate", STL_PARTS, "led_plate_x3", (BACK_DOWN,)),
    ("Lens", STL_PARTS, "lens_grey_x3", (FRONT_DOWN,)),
    ("Diffuser", STL_PARTS, "diffuser_white_x3", (FRONT_DOWN,)),
    ("LensDoor", STL_PARTS, "lens_door_x3", (BACK_DOWN,)),
    ("LensCoupons", STL_TESTS, "lens_coupons", ()),
    ("DiffuserCoupons", STL_TESTS, "diffuser_coupons", ()),
    ("JointCoupon", STL_TESTS, "joint_coupon", (FRONT_DOWN,)),
]
for name, folder, stem, turns in jobs:
    obj = doc.getObject(name)
    if obj is None:
        continue
    s = place(obj.Shape, *turns)
    path = folder / f"lamp_{stem}.stl"
    bb = write_stl(s, path, name, BED, BED_H)
    print(f"{name}: {size(bb)} -> {path.relative_to(common.PROJECT)}")
common.summary("export")
