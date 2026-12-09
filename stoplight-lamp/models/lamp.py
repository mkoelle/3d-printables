"""Parametric 3D-printed stoplight lamp: a wall-hanging traffic signal head
with three stacked sections, each with a translucent grey lens and rows of
WS2812B strip behind it. It started as a copy of the HOMIER traffic light
wall lamp and is now styled after a real signal. The firmware is
`stoplight_lamp` in the lab-rusty-chip repo.

Parts, all in one model (`StoplightLamp`):
- SectionBottom (green lens), SectionMid (yellow), SectionTop (red): the
  housings. Open at the back, rounded corners seen from the front, a
  chamfered front edge; the top one has a crowned top. Side walls are
  WallPerims thick, the top and bottom walls JointPerims, because they
  carry the joints: a tongue and groove, and four M3 bolts behind the LED
  plate. The bottom one takes the barrel jack, the button, a USB slot and
  a microphone sound hole in its floor.
- BackplateBottom, BackplateMid, BackplateTop: the signal's backplate, in
  three pieces, wider than the housing, with a raised border band round
  the outside (print it yellow, or cover it with reflective tape). Each
  piece closes its section's back with four screws into heat-set inserts,
  and has keyholes for hanging and vents. The bottom piece carries the
  ESP32 on two rails.
- LedPlate: white plate (print 3) with a reflector tube that runs forward
  to the lens. The strip rows lie in the plate's channels and pass under
  the tube through notches. Screwed down, the tube clamps the diffuser and
  lens into their seat, so they need no glue.
- Lens: thin translucent grey disc (print 3), and Diffuser: thin white disc
  behind it with concentric rings on its back, like a Fresnel lens (print 3).
- LensDoor: door ring and cap visor over each lens (print 3), screwed to
  the front with four M3 screws.
- LensCoupons, DiffuserCoupons: test discs, to choose LensT and DiffT.
- JointCoupon: both sides of a section joint, to test the fit.
- Assembly: everything in place, for looking at. Not exported.

Coordinates in mm: X across, Y from the front face (y=0) to the back,
Z up from the section's bottom. Section k (0 bottom, 1 middle, 2 top)
sits at z = k * SectionH in the Assembly; each backplate piece is drawn in
its section's coordinates too.

The lists below hold every parameter's default. options.toml, next to
models/, overrides any of them (and ROWS): the planner (`mise run planner`)
writes it. Change either and rerun. The Params spreadsheet only shows the
values used.
"""
import importlib
import json
import math
import sys
import tomllib
from pathlib import Path

import Part
from FreeCAD import Vector as V

LIB = str(Path(__file__).resolve().parents[1] / "lib")
if LIB in sys.path:
    sys.path.remove(LIB)
sys.path.insert(0, LIB)  # first, so these modules win over other projects'
import common
importlib.reload(common)
from common import PETG, box, check, cut, cyl_y, cyl_z, fuse, grams, solid

doc = common.new_model("StoplightLamp")

# --- Parameters -------------------------------------------------------------
# Main: the knobs you normally change. Advanced: finer details. Derived:
# computed below. All lengths in mm.
main = [
    ("SectionW", 140.0, "Section width (the housing's width)"),
    ("SectionH", 150.0, "Section height; three stack to the lamp's height"),
    ("Depth", 62.0, "Section depth, front face to back edge (the backplate adds BackT)"),
    ("LensD", 110.0, "Visible lens opening diameter"),
    ("LedGap", 25.0, "LED tops to the lens; at least the LED pitch, so the dots blend"),
    ("LensT", 1.0, "Grey lens thickness: choose it from the lens coupons"),
    ("DiffT", 0.6, "White diffuser disc behind the lens: choose it from the diffuser coupons; 0 for none"),
    ("BpMargin", 30.0, "Backplate border past the housing on every side; 0 for plain back covers"),
    ("Nozzle", 0.4, "Nozzle diameter; walls are whole perimeters of it"),
    ("Clr", 0.2, "Print clearance for all fits"),
    ("Bed", 220.0, "Square print bed size"),
    ("BedH", 220.0, "Print height limit"),
]
# Options: features on (1) or off (0).
options = [
    ("Visor", 1, "1: lens doors with visors; 0: door rings only"),
    ("Openwork", 0, "1: windows in the middle and top backplate pieces, which hold no electronics"),
    ("Horizontal", 0, "1: a second keyhole pair and side vents, so the lamp can also hang on its side, red on the left"),
]
advanced = [
    ("WallPerims", 4, "Side walls: perimeters of Nozzle"),
    ("JointPerims", 7, "Top and bottom walls, which carry the joints: perimeters of Nozzle"),
    ("EndPerims", 7, "Bottom section's floor and a flat top's roof, which carry no joint: perimeters of Nozzle"),
    ("FrontT", 3.0, "Front plate thickness; the lens seat is cut into it from inside"),
    ("SeatW", 4.0, "Lens seat ledge round the opening"),
    ("CornerR", 10.0, "Housing corner radius, seen from the front"),
    ("FrontChamfer", 1.5, "Chamfer round the housing's front edge"),
    ("CrownRise", 8.0, "Top section's crowned top: rise at the middle; 0 for a flat top"),
    ("Pitch", 1000 / 60, "LED pitch on a 60 LED/m strip"),
    ("StripW", 10.0, "Strip width"),
    ("StripT", 2.0, "Strip thickness, back of the PCB to the LED tops"),
    ("GrooveD", 0.6, "Strip channel depth in the LED plate"),
    ("PlateT", 2.0, "LED plate thickness"),
    ("TubeT", 2.0, "Reflector tube wall, from the LED plate to the diffuser"),
    ("Crush", 0.2, "The tube presses the diffuser this much, so the lens can't rattle"),
    ("NotchH", 3.5, "Notches in the tube's base where the strip rows and their wires pass"),
    ("PostD", 8.0, "LED plate post diameter"),
    ("PostInset", 8.0, "Post centre in from the inner walls (posts sit in the corners, below the boss notches)"),
    ("PilotD", 2.6, "Pilot hole for M3 screws threading into the plastic"),
    ("M3", 3.4, "M3 clearance hole"),
    ("InsertD", 4.0, "Hole for an M3 x 5.7 heat-set insert, in the backplate bosses"),
    ("InsertL", 6.5, "Heat-set insert hole depth"),
    ("BossD", 9.0, "Backplate screw boss diameter (two bosses on each side wall)"),
    ("BossZ", 55.0, "Bosses this far above and below the lens centre, clear of the strip rows"),
    ("BossL", 12.0, "Boss length in from the back edge"),
    ("JoinX", 45.0, "Section join bolts: X of the four M3 holes"),
    ("JoinFront", 6.0, "Join bolts: front pair this far behind the LED plate, so you can reach them"),
    ("JoinBack", 8.0, "Join bolts: back pair this far in from the back edge"),
    ("NutAF", 5.5, "M3 nut across flats"),
    ("NutT", 1.2, "Hex recess for the join nuts, in the upper section's floor"),
    ("TongueL", 80.0, "Joint tongue length, along X"),
    ("TongueW", 8.0, "Joint tongue width, along Y"),
    ("TongueH", 1.2, "Joint tongue height; the groove is 0.3 mm deeper"),
    ("TongueY", 10.0, "Joint tongue centre, back from the front face"),
    ("WireD", 14.0, "Wire hole between sections, behind the LED plate"),
    ("WireX", 25.0, "Wire hole X (clear of the boss at x=0)"),
    ("PlateHoleD", 10.0, "Wire holes through the LED plate at the strip's two ends"),
    ("PlateHoleX", 50.0, "Plate wire holes: X (start bottom left, end top right)"),
    ("PlateHoleZ", 50.0, "Plate wire holes: Z from the lens centre"),
    ("DoorOD", 135.0, "Lens door ring outside diameter"),
    ("DoorT", 3.0, "Lens door ring thickness"),
    ("DoorChamfer", 1.5, "Chamfer on the door ring's outer front edge"),
    ("DoorScrewR", 63.0, "Door screws: radius of the four, at 45 deg"),
    ("DoorBossD", 6.5, "Door screw bosses inside the front plate: diameter"),
    ("DoorBossL", 8.0, "Door screw bosses: length back from the front plate"),
    ("HeadD", 6.4, "M3 button head clearance (door screws, backplate counterbores)"),
    ("HeadT", 1.8, "Backplate counterbore depth, so the screw heads sit flush against the wall"),
    ("VisorL", 75.0, "Visor length at the top, out from the door"),
    ("VisorSlant", 20.0, "Visor end's slant, degrees: the visor gets shorter toward the bottom"),
    ("VisorT", 1.6, "Visor wall (4 perimeters)"),
    ("VisorGap", 2.0, "Visor inside radius past the lens opening"),
    ("VisorOpen", 90.0, "Visor's open angle at the bottom, degrees"),
    ("BackT", 3.0, "Backplate thickness"),
    ("MarginT", 3.0, "Backplate margin thickness, outside the housing (up to BackT); the band stands on it"),
    ("BpR", 15.0, "Backplate corner radius"),
    ("BorderW", 12.7, "Backplate border band width (1/2 in reflective tape)"),
    ("BorderT", 0.8, "Border band height: change filament to yellow where it starts (MarginT); 0 for none"),
    ("VentW", 3.0, "Backplate vent slot width"),
    ("VentL", 30.0, "Backplate vent slot length"),
    ("KeyHeadD", 9.0, "Keyhole: screw head hole"),
    ("KeySlotW", 4.5, "Keyhole: slot width"),
    ("KeySlotL", 10.0, "Keyhole: slot length, up from the head hole"),
    ("KeyX", 40.0, "Keyholes: X of the pair"),
    ("KeyZ", 30.0, "Keyholes: head hole this far down from the section's top"),
    ("JackD", 11.0, "Barrel jack hole in the bottom section's floor: measure your jack's thread"),
    ("JackX", 40.0, "Barrel jack hole X"),
    ("ButtonD", 8.0, "Button hole in the bottom section's floor, for the button's stem and cap"),
    ("ButtonX", -40.0, "Button hole X"),
    ("MicD", 3.0, "Sound hole in the bottom section's floor, for the optional INMP441 microphone"),
    ("MicX", -24.0, "Sound hole X (away from the barrel jack's leads)"),
    ("UsbW", 13.0, "USB slot in the bottom section's floor: across (fits the plug's moulding)"),
    ("UsbH", 9.0, "USB slot: front to back"),
    ("EspW", 28.5, "ESP32 dev board width"),
    ("EspL", 56.0, "ESP32 dev board length; it stands USB end down"),
    ("EspPinX", 12.7, "ESP32 header rows: X either side of the board's centre line"),
    ("EspStandoff", 22.0, "Rails hold the board's underside this far off the backplate"),
    ("EspPinH", 17.0, "Header pins and Dupont plugs under the board"),
    ("EspTopH", 3.5, "Tallest part on the board's top (USB socket, module)"),
    ("PcbT", 1.6, "Board thickness"),
    ("RailW", 3.0, "ESP32 rail width"),
    ("RailX", 6.0, "ESP32 rails: X either side of the board's centre line, between the pin rows"),
    ("TieW", 3.0, "Zip tie slot width, beside the board"),
    ("TieL", 5.0, "Zip tie slot length"),
    ("RingPitch", 4.0, "Diffuser rings: spacing"),
    ("RingW", 0.8, "Diffuser rings: width (2 lines)"),
    ("RingH", 0.4, "Diffuser rings: height; 0 for a plain diffuser"),
    ("CouponD", 30.0, "Coupon diameter"),
]
# LEDs in each strip row behind a lens, bottom to top. Rows are one Pitch
# apart. Must match `Layout::PRINTED` in the firmware (31 per lens).
ROWS = [5, 7, 7, 7, 5]
COUPON_T = [0.6, 0.8, 1.0, 1.2]       # lens coupon thicknesses
DIFF_COUPON_T = [0.6, 1.0, 1.4]       # diffuser coupon thicknesses

# options.toml: overrides, written by the planner. Only known names count.
OPTIONS_FILE = common.PROJECT / "options.toml"
OVERRIDES = tomllib.loads(OPTIONS_FILE.read_text()) if OPTIONS_FILE.exists() else {}
ROWS = [int(n) for n in OVERRIDES.get("ROWS", ROWS)]
P = {n: float(v) for n, v, _ in main + options + advanced}
unknown = sorted(set(OVERRIDES) - set(P) - {"ROWS"})
check(not unknown, f"options.toml names only known parameters (unknown: {', '.join(unknown)})")
P.update({k: float(v) for k, v in OVERRIDES.items() if k in P})
if OVERRIDES:
    print("options.toml: " + ", ".join(f"{k} = {v}" for k, v in OVERRIDES.items()))
g = P.get
Ws = g("Nozzle") * g("WallPerims")           # side walls
Wt = g("Nozzle") * g("JointPerims")          # top and bottom walls
We = g("Nozzle") * g("EndPerims")            # end walls with no joint
W, H, D = g("SectionW"), g("SectionH"), g("Depth")
InW = W - 2 * Ws
ZC = H / 2                                   # lens centre height
SeatD = g("LensD") + 2 * g("SeatW")
SeatDepth = g("LensT") + g("DiffT")
DiscD = SeatD - 2 * g("Clr")                 # lens and diffuser diameter
LedY = g("FrontT") + g("LedGap")             # plane of the LED tops
PlateY = LedY + g("StripT") - g("GrooveD")   # LED plate front face
PlateBack = PlateY + g("PlateT")
Behind = D - PlateBack
JoinY = [PlateBack + g("JoinFront"), D - g("JoinBack")]
WireY = (PlateBack + D - g("BossL")) / 2     # between the plate and the bosses
RowZ = [(i - (len(ROWS) - 1) / 2) * g("Pitch") for i in range(len(ROWS))]
RowLen = [n * g("Pitch") for n in ROWS]
GrooveW = g("StripW") + 0.6
TubeR0 = g("LensD") / 2
TubeR1 = TubeR0 + g("TubeT")
VisorR = g("LensD") / 2 + g("VisorGap")
BpW = W + 2 * g("BpMargin")
EspZ0 = We + 3                               # board's USB end, on the bottom section's floor
EspY = D - g("EspStandoff")                  # board's underside (the pin side)
UsbY = EspY - g("PcbT") - 1.6                # USB socket centre
InH = H - 2 * Wt                             # inside height of the middle section
posts = [(sx * (InW / 2 - g("PostInset")), ZC + sz * (InH / 2 - g("PostInset")))
         for sx in (-1, 1) for sz in (-1, 1)]
# backplate screw bosses, two on each side wall, sunk 1 mm into it
br = g("BossD") / 2
bosses = [(sx * (InW / 2 - br + 1), ZC + sz * g("BossZ")) for sx in (-1, 1) for sz in (-1, 1)]
door_screws = [(g("DoorScrewR") * math.cos(math.radians(a)), ZC + g("DoorScrewR") * math.sin(math.radians(a)))
               for a in (45, 135, 225, 315)]
derived = [
    ("WallSide", Ws, "Side walls: Nozzle * WallPerims"),
    ("WallJoint", Wt, "Top and bottom walls: Nozzle * JointPerims"),
    ("SeatD", SeatD, "Lens seat diameter: LensD + 2 * SeatW"),
    ("SeatDepth", SeatDepth, "Lens seat depth: LensT + DiffT"),
    ("DiscD", DiscD, "Lens and diffuser diameter: SeatD - 2 * Clr"),
    ("PlateY", PlateY, "LED plate front face, from the front"),
    ("Behind", Behind, "Room behind the LED plate"),
    ("BackplateW", BpW, "Backplate width: SectionW + 2 * BpMargin"),
    ("Pixels", 3 * sum(ROWS), "Pixels in the whole lamp (ROWS per lens)"),
    ("StripM", 3 * sum(ROWS) / 60, "Strip length used, m"),
    ("LampH", 3 * H + g("CrownRise") + 2 * g("BpMargin"), "Lamp height, backplate included"),
]
sheet = doc.addObject("Spreadsheet::Sheet", "Params")
for row, (name, value, note) in enumerate(main + options + advanced + derived, start=1):
    sheet.set(f"A{row}", name)
    sheet.set(f"B{row}", f"{float(P.get(name, value)):g}")
    sheet.set(f"C{row}", note + (" (options.toml)" if name in OVERRIDES else ""))

# --- Checks on the parameters ----------------------------------------------
max_r = max(math.hypot((i - (n - 1) / 2) * g("Pitch"), z)
            for n, z in zip(ROWS, RowZ) for i in range(n))
print(f"LEDs reach {max_r:.1f} mm from the lens centre (lens radius {g('LensD') / 2:g})")
check(max_r <= g("LensD") / 2 - 2, "every LED sits at least 2 mm inside the lens edge")
check(g("LedGap") >= g("Pitch"), "LedGap is at least the LED pitch")
check(SeatDepth <= g("FrontT") - 1.2, "lens seat leaves 1.2 mm of front plate")
post_r = min(math.hypot(x, z - ZC) for x, z in posts) - g("PostD") / 2
check(post_r > SeatD / 2 + 1 and post_r > TubeR1 + 1, "posts clear the lens seat and the reflector tube")
check(abs(RowZ[-1]) + GrooveW / 2 < g("BossZ") - br - g("Clr") - 0.3,
      "strip rows stay clear of the LED plate's notches for the bosses")
check(max(RowLen) / 2 + 2 < InW / 2 - g("Clr"), "longest strip row fits the LED plate")
check(abs(RowZ[-1]) + g("StripW") / 2 < g("PlateHoleZ") - g("PlateHoleD") / 2,
      "plate wire holes clear the strip rows")
check(math.hypot(g("PlateHoleX"), g("PlateHoleZ")) - g("PlateHoleD") / 2 > TubeR1 + 1,
      "plate wire holes sit outside the reflector tube")
check(TubeR1 <= DiscD / 2 - 1, "reflector tube presses on the diffuser, inside its edge")
check(PlateY - g("NotchH") <= LedY - 1.5, "tube notches leave 1.5 mm over the LEDs for the row wires")
print(f"Room behind the LED plate: {Behind:.1f} mm")
check(WireY - g("WireD") / 2 > PlateBack and WireY + g("WireD") / 2 < D - g("BossL"),
      "wire hole sits between the LED plate and the bosses")
nut_r = (g("NutAF") + 2 * g("Clr")) / math.sqrt(3)
check(JoinY[0] - nut_r > PlateBack + 1, "front join bolts and nuts sit behind the LED plate")
check(JoinY[1] + nut_r < D - 1, "back join bolts and nuts sit inside the back edge")
check(g("JoinX") - nut_r > g("WireX") + g("WireD") / 2 + 1, "join nuts clear the wire hole")
check(Wt - g("TongueH") - 0.3 >= 1.2, "joint groove leaves 1.2 mm of floor")
check(g("TongueY") - g("TongueW") / 2 - g("Clr") > g("FrontChamfer") + 1, "joint groove clears the front chamfer")
door_boss_r = g("DoorScrewR") - g("DoorBossD") / 2
check(door_boss_r >= SeatD / 2 + 0.5, "door screw bosses clear the lens seat")
check(door_boss_r >= TubeR1 + g("Clr") + 1, "door screw bosses clear the reflector tube")
check(g("DoorScrewR") - g("HeadD") / 2 >= VisorR + g("VisorT") + 0.5, "door screw heads clear the visor")
check(g("DoorScrewR") + g("HeadD") / 2 <= g("DoorOD") / 2, "door screw heads sit on the door ring")
check(g("DoorOD") / 2 <= min(W, H) / 2 - g("FrontChamfer") - 1, "door ring fits the section front")
slant = math.tan(math.radians(g("VisorSlant")))
if g("Visor"):
    visor_short = g("VisorL") - (VisorR + g("VisorT")) * (1 + math.cos(math.radians(g("VisorOpen") / 2))) * slant
    check(visor_short >= 20, f"visor is at least 20 mm long where it opens ({visor_short:.0f} mm)")
check(We >= 1.2, "end walls are at least 1.2 mm")
check(1.2 <= g("MarginT") <= g("BackT"), "backplate margin is 1.2 mm to BackT thick")
if g("BpMargin") > 0 and g("BorderT") > 0:
    check(g("BorderW") <= g("BpMargin") - 2, "border band fits on the backplate margin")
check(g("KeyX") + g("KeySlotL") + g("KeySlotW") / 2 + 2 <= InW / 2 - g("BossD") / 2 - 1 or not g("Horizontal"),
      "side keyhole slots stay inside the housing")
check(EspY - g("PcbT") - g("EspTopH") >= PlateBack + 2, "ESP32 fits between the backplate rails and the LED plate")
check(g("EspStandoff") >= g("EspPinH") + 4, "room under the ESP32 for its pins, plugs and wire bends")
check(g("RailX") + g("RailW") / 2 <= g("EspPinX") - 2.3, "ESP32 rails sit between the pin rows")
check(UsbY - g("UsbH") / 2 >= PlateBack + 0.5, "USB slot sits behind the LED plate")
check(min(abs(g("JackX")) - g("JackD") / 2, abs(g("ButtonX")) - g("ButtonD") / 2) >= g("UsbW") / 2 + 2,
      "USB slot clears the jack and button holes")
check(g("MicX") - 8 > g("ButtonX") + g("ButtonD") / 2 and g("MicX") + 8 < -g("UsbW") / 2,
      "room round the sound hole for the microphone board, clear of the button and USB holes")


# --- Shape helpers ------------------------------------------------------------
def face_at_y(shape, y):
    """The planar face of shape lying in the plane y."""
    return max((f for f in shape.Faces if abs(f.normalAt(0, 0).y) > 1 - 1e-9 and abs(f.CenterOfMass.y - y) < 1e-6),
               key=lambda f: f.Area)


def slab(face, y0, y1):
    """A face in an XZ plane, moved to y0 and extruded to y1."""
    f = face.copy()
    f.translate(V(0, y0 - f.Vertexes[0].Point.y, 0))
    return f.extrude(V(0, y1 - y0, 0))


def y_edges(shape, at_x):
    """Straight edges along Y with |x| == at_x."""
    out = []
    for e in shape.Edges:
        a, b = e.Vertexes[0].Point, e.Vertexes[-1].Point
        if abs(a.x - b.x) < 1e-6 and abs(a.z - b.z) < 1e-6 and abs(abs(a.x) - at_x) < 1e-6:
            out.append(e)
    return out


def hex_z(af, z0, z1, x, y):
    """Hexagonal prism along Z, af across flats, a corner pointing +Y (so
    the recess prints with a pointed roof when Y is up)."""
    r = af / math.sqrt(3)
    pts = [V(x + r * math.cos(math.radians(90 + 60 * i)), y + r * math.sin(math.radians(90 + 60 * i)), z0)
           for i in range(7)]
    return Part.Face(Part.makePolygon(pts)).extrude(V(0, 0, z1 - z0))


def outline(rise):
    """Housing seen from the front, extruded front to back: rounded corners,
    and a crowned top when rise > 0."""
    a, b, c, d = V(-W / 2, 0, 0), V(W / 2, 0, 0), V(W / 2, 0, H), V(-W / 2, 0, H)
    if rise > 0:
        top = Part.Arc(c, V(0, 0, H + rise), d).toShape()
        wire = Part.Wire([Part.makeLine(a, b), Part.makeLine(b, c), top, Part.makeLine(d, a)])
    else:
        wire = Part.makePolygon([a, b, c, d, a])
    s = Part.Face(wire).extrude(V(0, D, 0))
    return s.makeFillet(g("CornerR"), y_edges(s, W / 2))


def cavity_face(outer, z0, z1):
    """Inside of the housing seen from the front: the outline Ws in, cut
    flat at z0 and z1 (the thicker joint walls)."""
    f = face_at_y(outer, D).makeOffset2D(-Ws)
    z0 = z0 if z0 > Ws + 1e-3 else -1        # an end wall Ws thick: just the offset
    lim = Part.Face(Part.makePolygon([V(-W, D, z0), V(W, D, z0), V(W, D, z1), V(-W, D, z1), V(-W, D, z0)]))
    return f.common(lim).Faces[0]


CAVITY_MID = cavity_face(outline(0), Wt, H - Wt)


# --- Parts ------------------------------------------------------------------
def gusset(x, z):
    """45 deg support under a boss, from the side wall, so the boss prints
    without support when the section prints front face down."""
    sx = 1 if x > 0 else -1
    wall_x = sx * (InW / 2 + 0.5)            # half a mm into the wall
    inner = x - sx * br                      # boss's inner edge
    run = abs(wall_x - inner)
    y1 = D - g("BossL") + 0.01
    tri = Part.Face(Part.makePolygon([V(wall_x, y1, 0), V(inner, y1, 0),
                                      V(wall_x, y1 - run, 0), V(wall_x, y1, 0)]))
    return tri.extrude(V(0, 0, 2 * br)).translate(V(0, 0, z - br))


def section(top_joint, bottom_joint, power, rise=0.0):
    """One housing. top_joint / bottom_joint: that wall joins another
    section (tongue on top, groove and nut recesses underneath, bolt and
    wire holes in both). power: jack, button and USB holes in the floor.
    rise: crowned top."""
    floor = Wt if bottom_joint else We
    roof = Wt if top_joint else We
    outer = outline(rise)
    cav = cavity_face(outer, floor, H - roof if rise == 0 else H + rise + 10)
    outer = outer.makeChamfer(g("FrontChamfer"), face_at_y(outer, 0).Edges)
    shell = cut(outer, [slab(cav, g("FrontT"), D + 1)])
    adds = [cyl_y(g("PostD") / 2, g("FrontT") - 0.01, PlateY, x, z) for x, z in posts]
    adds += [cyl_y(br, D - g("BossL"), D, x, z) for x, z in bosses]
    adds += [gusset(x, z) for x, z in bosses]
    adds += [cyl_y(g("DoorBossD") / 2, g("FrontT") - 0.01, g("FrontT") + g("DoorBossL"), x, z)
             for x, z in door_screws]
    tl, tw, ty = g("TongueL") / 2, g("TongueW") / 2, g("TongueY")
    if top_joint:
        adds.append(box(-tl, tl, ty - tw, ty + tw, H - 0.01, H + g("TongueH")))
    s = fuse([shell] + adds)
    tools = [cyl_y(g("LensD") / 2, -1, g("FrontT") + 1, 0, ZC),
             cyl_y(SeatD / 2, g("FrontT") - SeatDepth, g("FrontT") + 1, 0, ZC)]
    tools += [cyl_y(g("PilotD") / 2, g("FrontT") + 1.5, PlateY + 1, x, z) for x, z in posts]
    tools += [cyl_y(g("InsertD") / 2, D - g("InsertL"), D + 1, x, z) for x, z in bosses]
    tools += [cyl_y(g("PilotD") / 2, -1, g("FrontT") + g("DoorBossL") - 1, x, z) for x, z in door_screws]
    for z0, z1, on in ((-1, Wt + 1, bottom_joint), (H - Wt - 1, H + g("TongueH") + 1, top_joint)):
        if on:
            tools += [cyl_z(g("M3") / 2, z0, z1, sx * g("JoinX"), y) for sx in (-1, 1) for y in JoinY]
            tools.append(cyl_z(g("WireD") / 2, z0, z1, g("WireX"), WireY))
    if bottom_joint:
        c = g("Clr")
        tools.append(box(-tl - c, tl + c, ty - tw - c, ty + tw + c, -1, g("TongueH") + 0.3))
        tools += [hex_z(g("NutAF") + 2 * c, Wt - g("NutT"), Wt + 1, sx * g("JoinX"), y)
                  for sx in (-1, 1) for y in JoinY]
    if power:
        tools.append(cyl_z(g("JackD") / 2, -1, floor + 1, g("JackX"), WireY))
        tools.append(cyl_z(g("ButtonD") / 2, -1, floor + 1, g("ButtonX"), WireY))
        tools.append(box(-g("UsbW") / 2, g("UsbW") / 2, UsbY - g("UsbH") / 2, UsbY + g("UsbH") / 2, -1, floor + 1))
        tools.append(cyl_z(g("MicD") / 2, -1, floor + 1, g("MicX"), WireY))
    return cut(s, tools)


def led_plate():
    """The plate fills the inside; the reflector tube stands on its front
    and reaches the diffuser. Notches in the tube's base let the strip rows
    and their wires through."""
    c = g("Clr")
    plate = slab(CAVITY_MID.makeOffset2D(-c), PlateY, PlateBack)
    tube = cut(cyl_y(TubeR1, g("FrontT") - g("Crush"), PlateY + 0.01, 0, ZC),
               [cyl_y(TubeR0, g("FrontT") - 1, PlateY + 1, 0, ZC)])
    tube = cut(tube, [box(-W, W, PlateY - g("NotchH"), PlateY + 1, ZC + z - GrooveW / 2 - c, ZC + z + GrooveW / 2 + c)
                      for z in RowZ])
    p = fuse([plate, tube])
    tools = [box(-L / 2 - 2, L / 2 + 2, PlateY - 1, PlateY + g("GrooveD"), ZC + z - GrooveW / 2, ZC + z + GrooveW / 2)
             for L, z in zip(RowLen, RowZ)]
    tools += [cyl_y(g("M3") / 2, PlateY - 1, PlateBack + 1, x, z) for x, z in posts]
    # slots so the plate slides in past the bosses and their gussets
    m = c + 0.3
    tools += [box(x - br - m if x > 0 else -InW, InW if x > 0 else x + br + m,
                  PlateY - 1, PlateBack + 1, z - br - m, z + br + m) for x, z in bosses]
    tools += [cyl_y(g("PlateHoleD") / 2, PlateY - 1, PlateBack + 1, sx * g("PlateHoleX"),
                    ZC + sx * g("PlateHoleZ")) for sx in (-1, 1)]
    return cut(p, tools)


def rings_y(y0, rmax):
    """Concentric rings on the face y0 of a disc at the lens centre, standing
    RingH toward +Y."""
    out, r = [], g("RingPitch")
    while r + g("RingW") / 2 <= rmax:
        out.append(cut(cyl_y(r + g("RingW") / 2, y0 - 0.01, y0 + g("RingH"), 0, ZC),
                       [cyl_y(r - g("RingW") / 2, y0 - 1, y0 + g("RingH") + 1, 0, ZC)]))
        r += g("RingPitch")
    return out


def disc(thickness, y0, rings=False):
    d = cyl_y(DiscD / 2, y0, y0 + thickness, 0, ZC)
    if rings and g("RingH") > 0:
        d = fuse([d] + rings_y(y0 + thickness, g("LensD") / 2 - 1))
    return d


def lens_door():
    """Door ring round the lens, with the cap visor (when Visor is on): open
    at the bottom, its end slanted so it's longest at the top."""
    r0, r1 = VisorR, VisorR + g("VisorT")
    y_door = -g("DoorT")
    ring = cut(cyl_y(g("DoorOD") / 2, y_door, 0, 0, ZC), [cyl_y(r0, y_door - 1, 1, 0, ZC)])
    rim = [e for e in face_at_y(ring, y_door).Edges if abs(e.Curve.Radius - g("DoorOD") / 2) < 1e-6]
    ring = ring.makeChamfer(g("DoorChamfer"), rim)
    holes = [cyl_y(g("M3") / 2, y_door - 1, 1, x, z) for x, z in door_screws]
    if not g("Visor"):
        return cut(ring, holes)
    y_tip = y_door - g("VisorL")
    tube = cut(cyl_y(r1, y_tip, y_door + 0.01, 0, ZC), [cyl_y(r0, y_tip - 1, 1, 0, ZC)])
    # open the bottom: a wedge of VisorOpen degrees about straight down
    a, big = math.radians(g("VisorOpen") / 2), 2 * r1
    fan = [V(big * math.sin(t), y_tip - 1, ZC - big * math.cos(t)) for t in (a * (i / 8 - 1) for i in range(17))]
    wedge = Part.Face(Part.makePolygon([V(0, y_tip - 1, ZC)] + fan + [V(0, y_tip - 1, ZC)])) \
        .extrude(V(0, g("VisorL") + 1.02, 0))
    # slant the end: everything in front of a plane through the top edge
    zt, zlo, zhi = ZC + r1, ZC - 2 * r1, ZC + 2 * r1

    def y_end(z):
        return y_tip + (zt - z) * slant
    end = Part.Face(Part.makePolygon([V(-200, y_end(zlo), zlo), V(-200, y_end(zhi), zhi),
                                      V(-200, y_tip - 300, zhi), V(-200, y_tip - 300, zlo),
                                      V(-200, y_end(zlo), zlo)])).extrude(V(400, 0, 0))
    tube = cut(tube, [wedge, end])
    return cut(fuse([ring, tube]), holes)


def backplates():
    """The backplate in three pieces, one per section, each in its section's
    coordinates: bottom, middle, top. With BpMargin 0, each piece is a plain
    back cover the shape of its section."""
    m, t, rise = g("BpMargin"), g("BackT"), g("CrownRise")
    rises = (0, 0, rise)
    if m <= 0:
        return [backplate_details(slab(face_at_y(outline(r), D), D, D + t), k) for k, r in enumerate(rises)]
    z_lo, z_hi = -m, 3 * H + rise + m
    full = box(-BpW / 2, BpW / 2, D, D + t, z_lo, z_hi)
    full = full.makeFillet(g("BpR"), y_edges(full, BpW / 2))
    front = face_at_y(full, D)
    y_m = D + t - g("MarginT")                # the margin's front face
    if y_m > D + 1e-3:                        # thinner margin: cut its front down, round the housing
        house = fuse([slab(face_at_y(outline(r), D).translated(V(0, 0, k * H)), D - 1, y_m + 1)
                      for k, r in enumerate(rises)])
        full = cut(full, [cut(slab(front, D - 1, y_m), [house])])
    if g("BorderT") > 0:
        band = front.cut(front.makeOffset2D(-g("BorderW"))).Faces[0]
        full = fuse([full, slab(band, y_m - g("BorderT"), y_m + 0.01)])
    out = []
    for k, (za, zb) in enumerate(((z_lo, H), (H, 2 * H), (2 * H, z_hi))):
        piece = full.common(box(-BpW, BpW, D - 5, D + t + 5, za, zb))
        piece.translate(V(0, 0, -k * H))
        out.append(backplate_details(piece, k))
    return out


def keyhole(x, z, along_x, y0, y1):
    """Keyhole tools: the head hole at (x, z) and a slot up (+Z), or toward
    +X (the top when the lamp hangs on its side). Also returns the area to
    keep solid round it, with Openwork."""
    hd, sw, sl = g("KeyHeadD"), g("KeySlotW"), g("KeySlotL")
    ex, ez = (x + sl, z) if along_x else (x, z + sl)
    slot = box(x, ex, y0, y1, z - sw / 2, z + sw / 2) if along_x else box(x - sw / 2, x + sw / 2, y0, y1, z, ez)
    tools = [cyl_y(hd / 2, y0, y1, x, z), slot, cyl_y(sw / 2, y0, y1, ex, ez)]
    # solid round it, out to the edge its slot points at, so no island is left
    keep = box(x - hd / 2 - 4, W if along_x else x + hd / 2 + 4, y0 - 1, y1 + 1,
               z - hd / 2 - 4, z + hd / 2 + 4 if along_x else H + 50)
    return tools, keep


def backplate_details(piece, k):
    """Screw holes, keyholes, vents (or windows, with Openwork) and, on the
    bottom piece (k 0), the ESP32 rails."""
    t, y0, y1 = g("BackT"), D - 1, D + g("BackT") + 1
    floor = We if k == 0 else Wt
    roof = We if k == 2 and g("CrownRise") <= 0 else Wt
    adds, tools, keep = [], [], []
    for x, z in bosses:  # screws into the inserts, heads flush with the back
        tools.append(cyl_y(g("M3") / 2, y0, y1, x, z))
        tools.append(cyl_y(g("HeadD") / 2, D + t - g("HeadT"), y1, x, z))
        keep.append(cyl_y(g("HeadD") / 2 + 4, y0 - 1, y1 + 1, x, z))
    holes = [(sx * g("KeyX"), H - g("KeyZ"), False) for sx in (-1, 1)]
    if g("Horizontal"):  # hanging on its side: +X is up; the first shares a head hole
        holes += [(g("KeyX"), H - g("KeyZ"), True), (g("KeyX"), g("KeyZ"), True)]
    for x, z, along_x in holes:
        kt, kk = keyhole(x, z, along_x, y0, y1)
        tools += kt
        keep.append(kk)
    if g("Openwork") and k > 0:  # no electronics here: windows instead of vents
        xi, s = InW / 2 - 6, 6
        for sx in (-1, 1):
            for za, zb in ((Wt + 6, ZC - s), (ZC + s, H - roof - 6)):
                xa, xb = sorted((sx * s, sx * xi))
                tools.append(cut(box(xa, xb, y0, y1, za, zb), keep))
    else:
        vl, vw = g("VentL") / 2, g("VentW")
        tools += [box(sx * 40 - vl, sx * 40 + vl, y0, y1, floor + 4, floor + 4 + vw) for sx in (-1, 1)]
        tools.append(box(-vl, vl, y0, y1, H - roof - 4 - vw, H - roof - 4))
        if g("Horizontal"):  # side vents, which are the top and bottom when it hangs on its side
            xv = InW / 2 - 4
            for sx in (-1, 1):
                xa, xb = sorted((sx * xv, sx * (xv - vw)))
                tools.append(box(xa, xb, y0, y1, ZC - vl, ZC + vl))
    if k == 0:
        z0, z1 = EspZ0 + 6, EspZ0 + g("EspL") - 6
        adds += [box(sx * g("RailX") - g("RailW") / 2, sx * g("RailX") + g("RailW") / 2, EspY, D + 0.01, z0, z1)
                 for sx in (-1, 1)]
        # zip tie: through two slots beside the board, along a channel in the back
        zt, tx = EspZ0 + g("EspL") / 2, g("EspW") / 2 + 2 + g("TieW") / 2
        tz = (zt - g("TieL") / 2, zt + g("TieL") / 2)
        tools += [box(sx * tx - g("TieW") / 2, sx * tx + g("TieW") / 2, y0, y1, *tz) for sx in (-1, 1)]
        tools.append(box(-tx, tx, D + t - 1.2, y1, *tz))
    return cut(fuse([piece] + adds), tools)


def esp32_envelope():
    """Room the ESP32 takes: the board and its top parts, and the two pin
    rows with plugs underneath."""
    yt = EspY - g("PcbT")
    z0, z1 = EspZ0, EspZ0 + g("EspL")
    env = [box(-g("EspW") / 2, g("EspW") / 2, yt - g("EspTopH"), EspY, z0, z1)]
    env += [box(sx * g("EspPinX") - 1.3, sx * g("EspPinX") + 1.3, EspY, EspY + g("EspPinH"), z0 + 2, z1 - 2)
            for sx in (-1, 1)]
    return fuse(env)


def coupons(thicknesses, rings):
    """One disc per thickness, with that many notches in its edge (1 =
    thinnest). rings: concentric rings on top, like the diffuser."""
    r, out = g("CouponD") / 2, []
    for i, t in enumerate(thicknesses):
        x = i * (g("CouponD") + 5)
        d = cyl_z(r, 0, t, x, 0)
        if rings and g("RingH") > 0:
            rr, adds = g("RingPitch"), []
            while rr + g("RingW") / 2 <= r - 2:
                adds.append(cut(cyl_z(rr + g("RingW") / 2, t - 0.01, t + g("RingH"), x, 0),
                                [cyl_z(rr - g("RingW") / 2, t - 1, t + g("RingH") + 1, x, 0)]))
                rr += g("RingPitch")
            d = fuse([d] + adds)
        notches = [box(x - 1, x + 1, r - 2.5, r + 1, -1, t + g("RingH") + 1).rotated(V(x, 0, 0), V(0, 0, 1), k * 20 - 10 * i)
                   for k in range(i + 1)]
        out.append(cut(d, notches))
    return Part.makeCompound(out)


rear_rings = g("DiffT") <= 0  # rings go on the rearmost disc
parts = {
    "SectionBottom": section(top_joint=True, bottom_joint=False, power=True),
    "SectionMid": section(top_joint=True, bottom_joint=True, power=False),
    "SectionTop": section(top_joint=False, bottom_joint=True, power=False, rise=g("CrownRise")),
    "LedPlate": led_plate(),
    "Lens": disc(g("LensT"), g("FrontT") - SeatDepth, rings=rear_rings),
    "LensDoor": lens_door(),
}
parts["BackplateBottom"], parts["BackplateMid"], parts["BackplateTop"] = backplates()
if g("DiffT") > 0:
    parts["Diffuser"] = disc(g("DiffT"), g("FrontT") - g("DiffT"), rings=True)
for name, shape in parts.items():
    solid(shape, name)
    doc.addObject("Part::Feature", name).Shape = shape
doc.addObject("Part::Feature", "LensCoupons").Shape = coupons(COUPON_T, rings=False)
doc.addObject("Part::Feature", "DiffuserCoupons").Shape = coupons(DIFF_COUPON_T, rings=True)
xa = g("TongueL") / 2 + 15
joint = Part.makeCompound([
    parts["SectionMid"].common(box(-xa, xa, -1, D + 1, H - 8, H + g("TongueH") + 1)),
    parts["SectionTop"].common(box(-xa, xa, -1, D + 1, -1, 8)),
])
doc.addObject("Part::Feature", "JointCoupon").Shape = joint

# --- Fit checks -------------------------------------------------------------
sec = parts["SectionMid"]
plate = parts["LedPlate"]
check(sec.common(plate).Volume < 1e-3, "LED plate clears the section (posts, bosses, walls)")
check(sec.common(parts["Lens"]).Volume < 1e-3, "lens drops into its seat")
check(sec.common(parts["LensDoor"]).Volume < 1e-3, "lens door sits on the front face")
check(plate.common(parts["Lens"]).Volume < 1e-3, "reflector tube clears the lens")
if "Diffuser" in parts:
    check(parts["Lens"].common(parts["Diffuser"]).Volume < 1e-3, "diffuser sits behind the lens")
    pressed = plate.common(parts["Diffuser"]).Volume
    expect = math.pi * (TubeR1 ** 2 - TubeR0 ** 2) * g("Crush")
    check(0.9 * expect < pressed < 1.1 * expect, "reflector tube presses the diffuser's edge, not its rings")
for k, name in enumerate(["Bottom", "Mid", "Top"]):
    check(parts["Section" + name].common(parts["Backplate" + name]).Volume < 1e-3,
          f"backplate sits on the {name.lower()} section's back edge")
strips = [box(-L / 2, L / 2, LedY, PlateY + g("GrooveD"), ZC + z - g("StripW") / 2, ZC + z + g("StripW") / 2)
          for L, z in zip(RowLen, RowZ)]
check(fuse(strips).common(plate).Volume < 1e-3, "strip rows lie in the channels and pass under the tube")
esp = esp32_envelope()
for name in ("SectionBottom", "LedPlate", "BackplateBottom"):
    check(esp.common(parts[name]).Volume < 1e-3, f"ESP32 clears the {name}")
for lower, upper in (("SectionBottom", "SectionMid"), ("SectionMid", "SectionTop")):
    check(parts[lower].common(parts[upper].translated(V(0, 0, H))).Volume < 1e-3,
          f"{lower}'s tongue fits {upper}'s groove")
# the plate slides in from the back past the bosses and gussets
back_face = max((f for f in plate.Faces
                 if abs(f.normalAt(0, 0).y - 1) < 1e-6 and abs(f.CenterOfMass.y - PlateBack) < 1e-6),
                key=lambda f: f.Area)
path = back_face.extrude(V(0, D + 1 - PlateBack, 0))
check(sec.common(path).Volume < 1e-3, "LED plate slides in from the back")
# the plate's posts land on the plate, not in a hole or groove
for x, z in posts:
    probe = cyl_y(g("PostD") / 2 - 0.5, PlateY, PlateY + 0.5, x, z).cut(
        cyl_y(g("M3") / 2 + 0.3, PlateY - 1, PlateY + 1, x, z))
    check(abs(probe.common(plate).Volume - probe.Volume) < 1e-2,
          f"LED plate rests on the post at ({x:.0f}, {z:.0f})")

# --- Assembly preview and weights -------------------------------------------
pieces = []
for k, name in enumerate(["Bottom", "Mid", "Top"]):
    for part in ["Section" + name, "Backplate" + name, "LedPlate", "Lens", "LensDoor"] + \
            (["Diffuser"] if "Diffuser" in parts else []):
        s = parts[part].copy()
        s.translate(V(0, 0, k * H))
        pieces.append(s)
doc.addObject("Part::Feature", "Assembly").Shape = Part.makeCompound(pieces)
for name in parts:
    doc.getObject(name).Visibility = False
for name in ("LensCoupons", "DiffuserCoupons", "JointCoupon"):
    doc.getObject(name).Visibility = False

housing = sum(grams(parts[n]) for n in ("SectionBottom", "SectionMid", "SectionTop",
                                         "BackplateBottom", "BackplateMid", "BackplateTop")) \
    + 3 * grams(parts["LensDoor"])
white = 3 * grams(parts["LedPlate"])
lens = 3 * grams(parts["Lens"], PETG)
diff = 3 * grams(parts["Diffuser"], PETG) if "Diffuser" in parts else 0
print(f"Lamp: {BpW:g} x {3 * H + g('CrownRise') + 2 * g('BpMargin'):g} mm with the backplate "
      f"(housing {W:g} x {3 * H + g('CrownRise'):g}), {D + g('BackT'):g} mm deep "
      f"plus {g('DoorT') + g('VisorL') * g('Visor'):g} mm doors" + (" and visors" if g("Visor") else ""))
print(f"Pixels: {3 * sum(ROWS)} ({sum(ROWS)} per lens, rows {ROWS}), {3 * sum(ROWS) / 60:.2f} m of strip")
print(f"Filament: housing, backplates and doors {housing:.0f} g PLA, LED plates {white:.0f} g white, "
      f"lenses {lens:.0f} g grey, diffusers {diff:.0f} g white")
if g("BpMargin") > 0 and g("BorderT") > 0:
    print(f"Border band: change to yellow filament at {g('MarginT'):g} mm on the backplates")
each = {}
for n in parts:
    mult = 3 if n in ("LedPlate", "Lens", "Diffuser", "LensDoor") else 1
    dens = PETG if n in ("Lens", "Diffuser") else common.PLA
    each[n] = round(grams(parts[n], dens), 1)
    print(f"  {n}: {each[n]:.0f} g" + (" each" if mult > 1 else ""))
common.save_model(doc)
failed = common.summary("lamp")
# for the planner: what this build used and weighed
(common.BUILD / "weights.json").write_text(json.dumps({
    "overrides": OVERRIDES, "rows": ROWS, "parts": each,
    "black": round(housing), "white": round(white), "lens": round(lens), "diffuser": round(diff),
    "size": [BpW, 3 * H + g("CrownRise") + 2 * g("BpMargin")], "failures": failed,
}, indent=1))
