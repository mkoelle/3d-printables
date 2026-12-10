"""Fixed mount for the laser's overview webcam (Foscam W21), so a bump to
the enclosure no longer moves the camera and spoils Rayforge's image
alignment.

The mount screws to the 19 mm MDF base board in the 2 in strip between
the Ortur Laser Master 2 S2's back rail and the enclosure's back edge.
A square mast holds a head that tilts the camera down over the bed.

Parts, all in one model (`LaserCameraMount`):
- Base: a plate with four countersunk holes for #6 wood screws and a
  socket for the mast, with two gussets.
- Tube (print 2): the mast, a plain hollow square tube. Every joint is
  pinned and clamped by two M3 bolts at right angles.
- Coupler: a square bar inside both tubes where they meet.
- Head: a socket on the mast's top, and a spine the camera's back lies
  against. A shelf carries the body's lower edge, and two zip ties
  through the spine hold it. The ties also lock the camera's own swivel
  and hinge, which a bump would otherwise move. The camera's clip hangs
  folded between the head's two cheeks.
- JointCoupon: a tube end and a coupler end, to test the fit.
- Assembly: everything in place, with the camera's outline, the bed, the
  back rail and the lid, for looking at. Not exported.

Coordinates in mm: X across the bed (0 on the mast, which sits on the
bed's centre line), Y forward from the mast's centre toward the front of
the laser, Z up from the base board's top. The head is built in its own
frame: u along the camera's view, w along the camera's up, both turned
about X by the tilt.

The lists below hold every parameter's default. options.toml, next to
models/, overrides any of them. The Params spreadsheet only shows the
values used. The camera sizes are estimates from photos until measured.
"""
import importlib
import json
import math
import sys
import tomllib
from pathlib import Path

import FreeCAD as App
import Part
from FreeCAD import Placement, Rotation
from FreeCAD import Vector as V

LIB = str(Path(__file__).resolve().parents[1] / "lib")
if LIB in sys.path:
    sys.path.remove(LIB)
sys.path.insert(0, LIB)  # first, so these modules win over other projects'
import common
importlib.reload(common)
from common import box, check, cut, fuse, grams, solid

doc = common.new_model("LaserCameraMount")

# --- Parameters -------------------------------------------------------------
main = [
    ("Lid", 313.0, "Enclosure's clear height above the base board: 330 mm outside, less its 17 mm top frame pipe"),
    ("LidClear", 20.0, "The camera and head stay this far below the lid"),
    ("BedZ", 3.5, "Bed surface (the sacrificial board) above the base board"),
    ("BedW", 390.0, "Work area across (X)"),
    ("BedL", 410.0, "Work area, back to front (Y)"),
    ("RailGap", 51.0, "Back rail to the enclosure's back edge, on the base board (2 in); the mast stands in the middle"),
    ("RailToBed", 38.0, "Bed's back edge to the back of the back rail (1 to 2 in)"),
    ("GantryTop", 170.0, "Highest point of the gantry, laser module, cable and air hose above the base board "
                         "(LM2 S2 is about 150 mm tall, plus its feet): measure"),
    ("HFov", 62.0, "Camera's horizontal view angle, degrees (W21 datasheet: 84 diagonal, 62 x 51)"),
    ("VFov", 51.0, "Camera's vertical view angle, degrees"),
    ("BackMargin", 30.0, "Strip along the bed's back edge the camera may miss (the back alignment targets are 45 mm in)"),
    ("Tilt", 0.0, "Camera pitch below horizontal, degrees; 0 aims it at the middle of the part it must see"),
    ("Clr", 0.2, "Print clearance for the joints"),
    ("Bed", 220.0, "Square print bed size"),
    ("BedH", 220.0, "Print height limit"),
]
camera = [
    ("CamW", 96.0, "Camera body width (estimate: measure)"),
    ("CamH", 30.0, "Camera body height, bottom edge to top edge (estimate: measure)"),
    ("CamD", 32.0, "Camera body depth, back face to lens face (estimate: measure)"),
    ("CoverH", 6.0, "Privacy cover's hinge above the body's top, at the middle (estimate)"),
    ("NeckH", 10.0, "Swivel neck: the body's bottom to the clip's top (estimate)"),
    ("PadW", 60.0, "Clip, folded: width (estimate)"),
    ("PadH", 18.0, "Clip, folded: thickness, below the neck (estimate)"),
    ("PadD", 30.0, "Clip, folded: depth, front to back (estimate)"),
]
advanced = [
    ("MastS", 25.0, "Mast tube outside size"),
    ("MastWall", 2.4, "Mast tube wall (6 perimeters of 0.4)"),
    ("SockL", 40.0, "Base and head sockets: depth the tube goes in; the coupler goes this far into each tube"),
    ("SockT", 3.0, "Base and head socket walls"),
    ("HoleY", 12.0, "Joint bolt along Y: this far from the tube's end"),
    ("HoleX", 30.0, "Joint bolt along X: this far from the tube's end"),
    ("M3", 3.4, "M3 clearance hole"),
    ("BoltSeat", 7.0, "Flat needed round each joint bolt for a washer or nut"),
    ("BaseW", 110.0, "Base plate width, along the rail (X)"),
    ("BaseD", 40.0, "Base plate depth (Y): fits the gap behind the rail"),
    ("BaseT", 5.0, "Base plate thickness"),
    ("GussetT", 5.0, "Gusset thickness"),
    ("GussetH", 22.0, "Gusset height at the socket"),
    ("ScrewD", 4.0, "#6 wood screw clearance hole"),
    ("CskD", 8.0, "Countersink diameter for the #6 screw heads (90 deg)"),
    ("ScrewX", 26.0, "Inner screw pair: X; the outer pair sits 8 mm in from the plate's ends"),
    ("ScrewY", 12.0, "Screws: Y either side of the centre line"),
    ("EnclClr", 3.0, "Nothing comes nearer than this to the enclosure's back edge"),
    ("HeadW", 80.0, "Head width (X)"),
    ("SpineT", 5.0, "Spine thickness"),
    ("ShelfL", 8.0, "Shelf under the body's bottom edge: depth from the spine, in front of it the swivel neck"),
    ("ShelfT", 4.0, "Shelf thickness"),
    ("PadClr", 2.0, "Room round the hanging clip, between the cheeks"),
    ("Lift", 5.0, "The clip hangs at least this far above the head's socket"),
    ("RoofT", 3.0, "Head socket's roof, under the hanging clip"),
    ("StrapW", 6.0, "Zip tie slot width (ties up to 4.8 mm)"),
    ("StrapT", 3.0, "Zip tie slot height"),
    ("StrapX", 35.0, "Zip tie slots: X either side of the middle, beside the clip"),
    ("CouplerL", 80.0, "Coupler length (half in each tube)"),
    ("CouponL", 45.0, "Joint coupon: length of each piece"),
]
OPTIONS_FILE = common.PROJECT / "options.toml"
OVERRIDES = tomllib.loads(OPTIONS_FILE.read_text()) if OPTIONS_FILE.exists() else {}
P = {n: float(v) for n, v, _ in main + camera + advanced}
unknown = sorted(set(OVERRIDES) - set(P))
check(not unknown, f"options.toml names only known parameters (unknown: {', '.join(unknown)})")
P.update({k: float(v) for k, v in OVERRIDES.items() if k in P})
if OVERRIDES:
    print("options.toml: " + ", ".join(f"{k} = {v}" for k, v in OVERRIDES.items()))
g = P.get

S, Wm, C = g("MastS"), g("MastWall"), g("Clr")
Si = S - 2 * Wm                    # tube inside
Sc = Si - 2 * C                    # coupler
Sk = S + 2 * C                     # socket inside
Sb = Sk + 2 * g("SockT")           # socket outside
RailBack = g("RailGap") / 2        # back face of the back rail
EnclY = -g("RailGap") / 2          # enclosure's back edge
BedBack = RailBack + g("RailToBed")  # the bed's back edge (bed Y = BedL there)
CamTopMax = g("Lid") - g("LidClear")

# The head's frame: body's back-bottom edge on the spine face is the origin.
WMin = -g("ShelfT") - g("StrapT") - 6       # spine's bottom end
WMax = g("CamH") + g("StrapT") + 5          # spine's top end
StrapW1 = -g("ShelfT") - g("StrapT") / 2 - 1  # lower slot, under the shelf
StrapW2 = g("CamH") + g("StrapT") / 2 + 1     # upper slot, over the body
PadU0 = (g("CamD") - g("PadD")) / 2           # the clip hangs centred under the body
PadW0, PadW1 = -g("NeckH") - g("PadH"), -g("NeckH")
ShelfX0 = g("PadW") / 2 + g("PadClr")         # cheeks and tie slots start outside the clip
LensUW = (g("CamD"), g("CamH") / 2)


def frame(tilt):
    """Unit vectors u (the view) and w (the camera's up) in (y, z)."""
    t = math.radians(tilt)
    return (math.cos(t), -math.sin(t)), (math.sin(t), math.cos(t))


def head_origin(tilt, head_z):
    """World (y, z) of the head frame's origin, the socket's top at head_z.
    The camera's clip, its lowest and furthest-back part, sits EnclClr from
    the enclosure's back edge and Lift above the socket's top."""
    u, w = frame(tilt)
    corners = [(a, b) for a in (PadU0, PadU0 + g("PadD")) for b in (PadW0, PadW1)]
    back = min(a * u[0] + b * w[0] for a, b in corners)
    low = min(a * u[1] + b * w[1] for a, b in corners)
    spine_back = min(a * u[0] + b * w[0] for a in (-g("SpineT"), 0) for b in (WMin, WMax))
    y0 = EnclY + g("EnclClr") - min(back, spine_back)
    return y0, head_z + g("Lift") - low


def to_world(o, tilt, a, b):
    u, w = frame(tilt)
    return o[0] + a * u[0] + b * w[0], o[1] + a * u[1] + b * w[1]


def camera_points(o, tilt):
    """World (y, z) of the camera's outline corners: body, cover, clip."""
    pts = [(a, b) for a in (0, g("CamD")) for b in (0, g("CamH"))]
    pts += [(g("CamD") * 0.6, g("CamH") + g("CoverH"))]
    pts += [(a, b) for a in (PadU0, PadU0 + g("PadD")) for b in (PadW0, PadW1)]
    return [to_world(o, tilt, a, b) for a, b in pts]


def head_points(o, tilt):
    return [to_world(o, tilt, a, b) for a in (-g("SpineT"), 0) for b in (WMin, WMax)]


# Bed coordinates: home is front-left, so bed Y = BedL at the back edge and
# 0 at the front; bed X runs across. The world Y of a bed point is
# BedBack + (BedL - bed Y).
def aim(lens):
    h = lens[1] - g("BedZ")
    near = math.atan2(h, BedBack + g("BackMargin") - lens[0])
    far = math.atan2(h, BedBack + g("BedL") - lens[0])
    return math.degrees((near + far) / 2), math.degrees(near - far)


# Solve the mast length and the tilt together: the tube length sets the
# lens height, which sets the aim, which sets the head's shape.
tilt = g("Tilt") or 55.0
TubeL = 120.0
for _ in range(8):
    head_z = g("BaseT") + 2 * TubeL
    o = head_origin(tilt, head_z)
    top = max(z for _, z in camera_points(o, tilt) + head_points(o, tilt))
    TubeL = math.floor((TubeL + (CamTopMax - top) / 2) * 2) / 2
    head_z = g("BaseT") + 2 * TubeL
    o = head_origin(tilt, head_z)
    lens = to_world(o, tilt, *LensUW)
    if not g("Tilt"):
        tilt = round(aim(lens)[0] * 2) / 2
HeadZ = g("BaseT") + 2 * TubeL
O = head_origin(tilt, HeadZ)
LENS = to_world(O, tilt, *LensUW)
U, W = frame(tilt)

derived = [
    ("TiltUsed", tilt, "Camera pitch below horizontal, degrees"),
    ("TubeL", TubeL, "Each mast tube's length (two)"),
    ("HeadZ", HeadZ, "Mast top (the head socket's roof) above the base board"),
    ("LensY", LENS[0], "Lens in front of the mast's centre"),
    ("LensZ", LENS[1], "Lens above the base board"),
    ("LensH", LENS[1] - g("BedZ"), "Lens above the bed"),
    ("LensBehindBed", BedBack - LENS[0], "Lens behind the bed's back edge"),
    ("TubeIn", Si, "Tube inside: MastS - 2 * MastWall"),
    ("CouplerS", Sc, "Coupler size: TubeIn - 2 * Clr"),
    ("SocketIn", Sk, "Socket inside: MastS + 2 * Clr"),
    ("SocketOut", Sb, "Socket outside"),
]
sheet = doc.addObject("Spreadsheet::Sheet", "Params")
for row, (name, value, note) in enumerate(main + camera + advanced + derived, start=1):
    sheet.set(f"A{row}", name)
    sheet.set(f"B{row}", f"{float(P.get(name, value)):g}")
    sheet.set(f"C{row}", note + (" (options.toml)" if name in OVERRIDES else ""))

# --- Checks on the layout -------------------------------------------------------
cam = camera_points(O, tilt)
top = max(z for _, z in cam + head_points(O, tilt))
print(f"Camera tilt {tilt:g} deg down; lens {LENS[1] - g('BedZ'):.0f} mm above the bed, "
      f"{BedBack - LENS[0]:.0f} mm behind its back edge; mast tubes 2 x {TubeL:g} mm")
print(f"Top of camera and head {top:.0f} mm above the base board, lid at {g('Lid'):g}")
check(top <= CamTopMax + 0.01, f"camera and head stay {g('LidClear'):g} mm below the lid")
low = min(z for y, z in cam if y > RailBack)
check(low >= g("GantryTop") + 10, f"camera is at least 10 mm above the gantry ({low:.0f} mm, gantry {g('GantryTop'):g})")
check(min(y for y, _ in cam + head_points(O, tilt)) >= EnclY + g("EnclClr") - 0.01,
      "camera and head stay inside the enclosure's back edge")
check(g("BaseD") <= g("RailGap") - 2 * g("EnclClr"), "base fits between the back rail and the enclosure")
check(Sb <= g("BaseD"), "mast socket fits on the base")

t = math.radians(tilt)
th, tv = math.tan(math.radians(g("HFov") / 2)), math.tan(math.radians(g("VFov") / 2))
h = LENS[1] - g("BedZ")


def seen(dy, x):
    """(horizontal, vertical) position in the picture of a bed point dy in
    front of the lens: 1 is the picture's edge."""
    f = dy * math.cos(t) + h * math.sin(t)
    up = dy * math.sin(t) - h * math.cos(t)
    return abs(x) / f / th, abs(up) / f / tv


front = BedBack + g("BedL") - LENS[0]
need = BedBack + g("BackMargin") - LENS[0]
back = BedBack - LENS[0]
fx, fz = seen(front, g("BedW") / 2)
nz = seen(need, 0)[1]
check(fx <= 1 and fz <= 1, f"camera sees the bed's front corners ({max(fx, fz):.2f} of the half view)")
check(nz <= 1, f"camera sees to {g('BackMargin'):g} mm from the bed's back edge ({nz:.2f})")
bz = seen(back, 0)[1]
fb = back * math.cos(t) + h * math.sin(t)
back_w = min(g("BedW"), 2 * fb * th) if bz <= 1 else 0
print(f"Picture: front corners at {fx:.2f} across, {fz:.2f} up; back edge "
      + (f"in view, {back_w:.0f} of {g('BedW'):g} mm wide" if bz <= 1 else "out of view"))


# --- Shapes -------------------------------------------------------------------
def hole_x(z, length, y=0.0):
    return Part.makeCylinder(g("M3") / 2, length, V(-length / 2, y, z), V(1, 0, 0))


def hole_y(z, length, x=0.0):
    return Part.makeCylinder(g("M3") / 2, length, V(x, -length / 2, z), V(0, 1, 0))


def joint_holes(z_end, sign):
    """The two joint bolts near a tube end at z_end; sign +1 if the tube runs
    up from it, -1 if down."""
    return [hole_y(z_end + sign * g("HoleY"), 4 * S), hole_x(z_end + sign * g("HoleX"), 4 * S)]


def tube(length, top_holes=True):
    outer = box(-S / 2, S / 2, -S / 2, S / 2, 0, length)
    inner = box(-Si / 2, Si / 2, -Si / 2, Si / 2, -1, length + 1)
    return cut(outer.cut(inner), joint_holes(0, 1) + (joint_holes(length, -1) if top_holes else []))


def coupler(length):
    bar = box(-Sc / 2, Sc / 2, -Sc / 2, Sc / 2, -length / 2, length / 2)
    return cut(bar, joint_holes(0, 1) + joint_holes(0, -1))


def countersunk(x, y):
    r, rk = g("ScrewD") / 2, g("CskD") / 2
    shaft = Part.makeCylinder(r, g("BaseT") + 2, V(x, y, -1))
    cone = Part.makeCone(r, rk, rk - r, V(x, y, g("BaseT") - (rk - r)))
    top = Part.makeCylinder(rk, 2, V(x, y, g("BaseT")))
    return [shaft, cone, top]


def gusset(sign):
    """Triangular gusset along X on the centre line, from the socket out."""
    x0, x1 = sign * Sb / 2, sign * (g("BaseW") / 2 - 3)
    z0, z1 = g("BaseT"), g("BaseT") + g("GussetH")
    pts = [V(x0, 0, z0), V(x1, 0, z0), V(x0, 0, z1), V(x0, 0, z0)]
    face = Part.Face(Part.makePolygon(pts))
    s = face.extrude(V(0, g("GussetT"), 0))
    s.translate(V(0, -g("GussetT") / 2, 0))
    return s


def base():
    z0 = g("BaseT")
    plate = box(-g("BaseW") / 2, g("BaseW") / 2, -g("BaseD") / 2, g("BaseD") / 2, 0, z0)
    sock = box(-Sb / 2, Sb / 2, -Sb / 2, Sb / 2, z0 - 0.01, z0 + g("SockL"))
    body = fuse([plate, sock, gusset(1), gusset(-1)])
    pocket = box(-Sk / 2, Sk / 2, -Sk / 2, Sk / 2, z0, z0 + g("SockL") + 1)
    tools = [pocket] + joint_holes(z0, 1)
    xs = (g("ScrewX"), g("BaseW") / 2 - 8)
    for x in xs + tuple(-x for x in xs):
        for y in (g("ScrewY"), -g("ScrewY")):
            tools += countersunk(x, y)
    return cut(body, tools), xs


def local_box(x0, x1, a0, a1, b0, b1):
    """Box in the head's frame (u from a0 to a1, w from b0 to b1), in the
    world at the head's place (socket top at z=0)."""
    s = box(x0, x1, a0, a1, b0, b1)
    s.Placement = Placement(V(0, O[0], O[1] - HeadZ), Rotation(V(1, 0, 0), -tilt)).multiply(s.Placement)
    return s


def head():
    """The head with its socket's top at z=0."""
    hw = g("HeadW") / 2
    spine = local_box(-hw, hw, -g("SpineT"), 0, WMin, WMax)
    # one shelf across the whole width, so it grows from the bed when the
    # head prints on its side; the swivel neck stands in front of it
    shelves = [local_box(-hw, hw, 0, g("ShelfL"), -g("ShelfT"), 0)]
    # fill: the hull of the socket's top and the spine's bottom end, in YZ
    pts = [(-Sb / 2, 0.0), (Sb / 2, 0.0)]
    pts += [(y, z - HeadZ) for y, z in (to_world(O, tilt, a, WMin) for a in (-g("SpineT"), 0))]
    hull = convex_hull(pts)
    face = Part.Face(Part.makePolygon([V(-hw, y, z) for y, z in hull + hull[:1]]))
    fill = face.extrude(V(2 * hw, 0, 0))
    # socket: full head width at the top, tapering at 45 deg to the socket's
    # width, so the head prints on its side without supports
    taper = hw - Sb / 2
    prof = [(-hw, 0), (hw, 0), (Sb / 2, -taper), (Sb / 2, -g("SockL")), (-Sb / 2, -g("SockL")),
            (-Sb / 2, -taper), (-hw, 0)]
    sf = Part.Face(Part.makePolygon([V(x, -Sb / 2, z) for x, z in prof]))
    sock = sf.extrude(V(0, Sb, 0))
    body = fuse([spine, fill, sock] + shelves)
    # room for the clip hanging between the cheeks, above the socket
    clip = local_box(-ShelfX0, ShelfX0, 0, 200, -200, -g("ShelfT")).common(box(-hw, hw, -200, 200, g("RoofT"), 400))
    pocket = box(-Sk / 2, Sk / 2, -Sk / 2, Sk / 2, -g("SockL") - 1, 0)
    slots = []
    for sx in (1, -1):
        for b in (StrapW1, StrapW2):
            x = sx * g("StrapX")
            slots.append(local_box(x - g("StrapW") / 2, x + g("StrapW") / 2, -g("SpineT") - 1, 1,
                                   b - g("StrapT") / 2, b + g("StrapT") / 2))
    return cut(body, [clip, pocket] + slots + joint_holes(0, -1)), taper


def convex_hull(pts):
    pts = sorted(set(pts))

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lower, upper = [], []
    for p in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], p) <= 0:
            lower.pop()
        lower.append(p)
    for p in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], p) <= 0:
            upper.pop()
        upper.append(p)
    return lower[:-1] + upper[:-1]


def camera_outline():
    """The camera (body, cover, folded clip) in place, socket top at z=0."""
    hw = g("CamW") / 2
    parts = [local_box(-hw, hw, 0, g("CamD"), 0, g("CamH")),
             local_box(-12, 12, g("CamD") * 0.3, g("CamD") * 0.7, g("CamH"), g("CamH") + g("CoverH")),
             local_box(-4, 4, PadU0 + g("PadD") / 2 - 4, PadU0 + g("PadD") / 2 + 4, PadW1, 0),
             local_box(-g("PadW") / 2, g("PadW") / 2, PadU0, PadU0 + g("PadD"), PadW0, PadW1)]
    return Part.makeCompound(parts)


# --- Build ------------------------------------------------------------------------
base_shape, screw_xs = base()
parts = {
    "Base": solid(base_shape, "Base"),
    "Tube": solid(tube(TubeL), "Tube"),
    "Coupler": solid(coupler(g("CouplerL")), "Coupler"),
}
head_shape, taper = head()
parts["Head"] = solid(head_shape, "Head")
for name, shape in parts.items():
    doc.addObject("Part::Feature", name).Shape = shape
coupon = Part.makeCompound([tube(g("CouponL"), top_holes=False),
                            coupler(2 * g("CouponL")).common(box(-S, S, -S, S, 0, g("CouponL")))
                            .translated(V(2 * S, 0, 0))])
doc.addObject("Part::Feature", "JointCoupon").Shape = coupon

# --- Checks on the parts ----------------------------------------------------------
cam_shape = camera_outline()
check(cam_shape.common(parts["Head"]).Volume < 1e-3, "camera and its clip clear the head")
check(g("HoleX") - g("BoltSeat") / 2 >= taper, "head's X joint bolt sits on the straight part of its socket")
check(g("BaseT") + g("GussetH") <= g("BaseT") + g("HoleX") - g("BoltSeat") / 2,
      "base's X joint bolt sits above the gussets")
check(g("HoleX") + g("BoltSeat") / 2 <= g("SockL"), "joint bolts sit inside the sockets")
check(g("Lift") >= g("RoofT") + 1, "hanging clip clears the head socket's roof")
check(g("CouplerL") / 2 >= g("HoleX") + g("BoltSeat") / 2, "coupler reaches past the joint bolts")
check(g("ScrewY") + g("CskD") / 2 <= g("BaseD") / 2 - 1, "screw heads fit on the base")
check(g("ScrewY") - g("CskD") / 2 >= g("GussetT") / 2 + 1, "screw heads clear the gussets")
check(screw_xs[0] - g("CskD") / 2 >= Sb / 2 + 1, "inner screws clear the socket")
check(g("StrapX") + g("StrapW") / 2 <= g("HeadW") / 2 - 2, "zip tie slots sit inside the spine")
check(ShelfX0 + 4 <= g("HeadW") / 2, "cheeks have room beside the clip")
check(g("StrapX") - g("StrapW") / 2 >= ShelfX0, "zip ties pass beside the clip")
for sx in (1, -1):
    x = sx * g("StrapX")
    path = local_box(x - g("StrapW") / 2, x + g("StrapW") / 2, 0.5, g("CamD"),
                     StrapW1 - g("StrapT") / 2, -g("ShelfT"))
    check(path.common(parts["Head"]).Volume < 1e-3, "zip ties have a clear path under the shelf")

# --- Assembly preview and weights ---------------------------------------------------
pieces = [parts["Base"],
          parts["Tube"].translated(V(0, 0, g("BaseT"))),
          parts["Tube"].translated(V(0, 0, g("BaseT") + TubeL)),
          parts["Coupler"].translated(V(0, 0, g("BaseT") + TubeL)),
          parts["Head"].translated(V(0, 0, HeadZ))]
doc.addObject("Part::Feature", "Assembly").Shape = Part.makeCompound(pieces)
# What isn't printed, for looking at: (shape, what it is, color, transparency %)
EnclW = 650.0  # the enclosure's footprint; the base board is at least this big
ghosts = {
    "CameraOutline": (cam_shape.translated(V(0, 0, HeadZ)),
                      "Not printed: Foscam W21 webcam (estimated size)", (0.05, 0.05, 0.06), 0),
    "BaseBoard": (box(-EnclW / 2, EnclW / 2, EnclY, EnclY + EnclW, -19, 0),
                  "Not printed: 3/4 in MDF base board", (0.55, 0.42, 0.28), 0),
    "BedOutline": (box(-g("BedW") / 2, g("BedW") / 2, BedBack, BedBack + g("BedL"), 0, g("BedZ")),
                   "Not printed: 3.5 mm MDF sacrificial board (the work area)", (0.80, 0.66, 0.47), 0),
    "BackRail": (box(-g("BedW") / 2 - 60, g("BedW") / 2 + 60, RailBack, RailBack + 20, g("BedZ"), 40),
                 "Not printed: laser frame's back rail (aluminium)", (0.72, 0.74, 0.77), 0),
    "LidLine": (box(-EnclW / 2, EnclW / 2, EnclY, EnclY + 60, g("Lid"), g("Lid") + 1),
                "Not printed: enclosure lid, inside (orange window)", (0.95, 0.45, 0.10), 60),
}
for name, (shape, what, rgb, transparency) in ghosts.items():
    obj = doc.addObject("Part::Feature", name)
    obj.Shape = shape
    obj.Label2 = what
    if App.GuiUp:
        obj.ViewObject.ShapeColor = rgb
        obj.ViewObject.Transparency = transparency
if App.GuiUp:
    doc.Assembly.ViewObject.ShapeColor = (0.30, 0.31, 0.33)  # the printed parts, PLA
for name in list(parts) + ["JointCoupon"]:
    doc.getObject(name).Visibility = False

count = {"Base": 1, "Tube": 2, "Coupler": 1, "Head": 1}
each = {n: round(grams(parts[n]), 1) for n in parts}
total = sum(each[n] * count[n] for n in parts)
print(f"Filament: about {total:.0f} g PLA (solid volume): "
      + ", ".join(f"{n} {each[n]:.0f} g" + (f" x {count[n]}" if count[n] > 1 else "") for n in parts))
print("Hardware: 4 #6 countersunk wood screws, 8 M3 x 35 bolts with nuts and washers, 2 zip ties")
common.save_model(doc)
failed = common.summary("mount")
(common.BUILD / "weights.json").write_text(json.dumps({
    "overrides": OVERRIDES, "tilt": tilt, "tube": TubeL, "parts": each, "failures": failed,
}, indent=1))
