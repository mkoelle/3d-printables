# Laser camera mount: agent notes

Read `README.md` first (parts, layout, decisions, status) and `TESTING.md`.
This file covers how to work on the code.

## Layout

- `models/`: the scripts you run, one per build step: `mount.py` (the
  `LaserCameraMount` model: every part, the `JointCoupon`, and an
  `Assembly` preview, plus unprinted context objects in their own colors:
  `CameraOutline`, `BaseBoard`, `BedOutline`, `BackRail`, `LidLine`, each
  described in its Label2) and `export.py` (STLs; it skips those).
- `lib/common.py`: imported only. Project paths, `open_model` /
  `new_model` / `save_model`, shapes (`box`, `cyl_y`, `cyl_z`, `fuse`,
  `cut`), `place` / `write_stl` for print orientation and export, `grams`,
  `check`, `solid`, `summary`. This project's own copy: projects never
  import each other.
- `build/`: the generated `.FCStd` model and `weights.json` (tilt, tube
  length, part weights and failed checks), not in git. `stl/parts/`: the
  mount. `stl/tests/`: the coupon.
- `options.toml`: overrides for the defaults in `mount.py`. Keep it empty
  in git unless the user chose values (measured camera sizes, say): the
  committed STLs are built from it.

## Running the scripts

- Scripts run inside the FreeCAD GUI (FreeCAD 1.1, macOS) with the MCP
  addon's RPC server started. Build with mise from `laser-camera-mount/`:
  `mise run build` (a few seconds), `mise run mount`, `mise run export`.
- Run builds through mise or `python3 ../tools/fc.py models/<script>.py`,
  not MCP `execute_code`: `fc.py` locks and exits non-zero on a failed
  check. Use `execute_code` only to inspect, with `include_screenshot:
  false` unless you need to see the model.
- When you add an input to a script, add it to that task's `sources` in
  `mise.toml`.

## Verifying a change

Each script ends with `<script>: ALL CHECKS PASS` or lists the failed
checks. `mount.py` also prints the tilt, the lens position, the tube
length, what the camera sees and the filament weight: update the README
when they change.

## Conventions

- Units mm. X across the bed (0 on the mast, on the bed's centre line), Y
  forward from the mast's centre toward the front of the laser, Z up from
  the base board's top. Bed coordinates in Rayforge have home at the
  front left, so bed Y = `BedL` at the back edge.
- The head is built in its own frame (`local_box`): u along the camera's
  view, w along the camera's up, origin at the body's back-bottom edge on
  the spine. `head_origin` places it so the hanging clip (the furthest
  back and lowest part) sits `EnclClr` from the enclosure and `Lift` above
  the socket.
- The mast length and the tilt are solved together in a loop: `Tilt` 0
  means aim at the middle of the part of the bed the camera must see.
  `TubeL` comes out so the camera's top is `LidClear` below the lid.
- Every joint has two M3 bolts at `HoleY` (across Y) and `HoleX` (across X)
  from the tube's end, so the tubes are identical and either end fits.
- Print orientation is set in `export.py`: base plate down, tubes,
  coupler and coupon lying on their side, head on its side (X down; its
  socket tapers at 45° so it needs no supports).
