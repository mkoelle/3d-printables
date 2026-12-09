"""Helpers shared by the stoplight lamp scripts: project paths, models,
shapes, print placement, STL export and checks.

Import from the scripts in models/, which put this folder on sys.path and
reload it (see CLAUDE.md). Projects don't import each other, so this is
this project's own copy of the helpers the top hat also has.
"""
from pathlib import Path

import FreeCAD as App
import MeshPart
import Part
from FreeCAD import Vector as V

PROJECT = Path(__file__).resolve().parents[1]
BUILD = PROJECT / "build"               # generated .FCStd models, not in git
STL_PARTS = PROJECT / "stl" / "parts"   # the lamp
STL_TESTS = PROJECT / "stl" / "tests"   # test coupons

PLA = 1.24e-3  # g per mm3
PETG = 1.27e-3


# --- Models -----------------------------------------------------------------
def model_path(name):
    return BUILD / f"{name}.FCStd"


def open_model(name):
    """The open document `name`, opened from build/ if needed."""
    if name not in App.listDocuments():
        if not model_path(name).exists():
            raise FileNotFoundError(f"{model_path(name)} not built yet: run models/lamp.py first")
        App.openDocument(str(model_path(name)))
    return App.getDocument(name)


def new_model(name):
    """A fresh, empty document `name` (an open one is closed first)."""
    if name in App.listDocuments():
        App.closeDocument(name)
    return App.newDocument(name)


def save_model(doc):
    """Recompute, fit the view and save doc to build/<name>.FCStd."""
    doc.recompute()
    if App.GuiUp:
        import FreeCADGui as Gui
        Gui.activeDocument().activeView().viewIsometric()
        Gui.SendMsgToActiveView("ViewFit")
    BUILD.mkdir(exist_ok=True)
    doc.saveAs(str(model_path(doc.Name)))


# --- Shapes -----------------------------------------------------------------
def box(x0, x1, y0, y1, z0, z1):
    """Axis-aligned box between the given coordinates."""
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, V(x0, y0, z0))


def cyl_y(r, y0, y1, x, z):
    """Cylinder of radius r along Y from y0 to y1, its axis at (x, z)."""
    return Part.makeCylinder(r, y1 - y0, V(x, y0, z), V(0, 1, 0))


def cyl_z(r, z0, z1, x, y):
    """Cylinder of radius r along Z from z0 to z1, its axis at (x, y)."""
    return Part.makeCylinder(r, z1 - z0, V(x, y, z0), V(0, 0, 1))


def fuse(shapes):
    """Fuse in one boolean (chained pairwise fuses can yield invalid solids)."""
    s = shapes[0].fuse(shapes[1:]) if len(shapes) > 1 else shapes[0]
    return refined(s)


def cut(shape, tools):
    """shape minus every tool, in one boolean."""
    return refined(shape.cut(tools)) if tools else shape


def refined(shape):
    """removeSplitter() when the result stays valid, else the shape as is.
    Works on a copy: a boolean result shares geometry with its inputs."""
    r = shape.copy().removeSplitter()
    return r if r.isValid() else shape


def place(shape, *turns):
    """Copy of shape rotated by each (axis, deg) in turn about the origin,
    then centred on the origin with its lowest point at z=0."""
    s = shape.copy()
    for axis, deg in turns:
        s.rotate(V(), axis, deg)
    bb = s.optimalBoundingBox()
    s.translate(V(-bb.Center.x, -bb.Center.y, -bb.ZMin))
    return s


def write_stl(shape, path, what, bed, bed_h, deflection=0.05):
    """Mesh a placed shape to path and check it fits the bed (bed x bed,
    bed_h tall). Returns its bounding box."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    MeshPart.meshFromShape(Shape=shape, LinearDeflection=deflection,
                           AngularDeflection=0.1, Relative=False).write(str(path))
    bb = shape.optimalBoundingBox()
    check(bb.XLength <= bed and bb.YLength <= bed and bb.ZLength <= bed_h, f"{what} fits the printer")
    return bb


def size(bb):
    return f"{bb.XLength:.1f} x {bb.YLength:.1f} x {bb.ZLength:.1f} mm"


def grams(shape, density=PLA):
    return shape.Volume * density


# --- Checks -----------------------------------------------------------------
# Scripts call check() for each pass/fail condition they print, then
# summary() once at the end, which prints ALL CHECKS PASS or the failures.
FAILURES = []


def check(ok, what):
    """Record a failed check; returns ok so it can sit inside a print."""
    if not ok:
        FAILURES.append(what)
    return ok


def solid(shape, what):
    """Check shape is valid and one solid; returns shape."""
    check(shape.isValid(), f"{what} is a valid shape")
    check(len(shape.Solids) == 1, f"{what} is one solid (has {len(shape.Solids)})")
    return shape


def summary(script):
    if FAILURES:
        print(f"{script}: {len(FAILURES)} CHECK(S) FAILED")
        for f in FAILURES:
            print(f"  FAIL {f}")
    else:
        print(f"{script}: ALL CHECKS PASS")
    failed = list(FAILURES)
    FAILURES.clear()
    return failed
