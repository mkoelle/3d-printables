# Stoplight lamp project: agent notes

Read `README.md` first (parts, decisions, status) and `TESTING.md`. This
file covers how to work on the code.

## Layout

- `models/`: the scripts you run, one per build step: `lamp.py` (the
  `StoplightLamp` model, every part plus `LensCoupons`, `DiffuserCoupons`,
  `JointCoupon` and an `Assembly` preview) and `export.py` (STLs).
- `lib/common.py`: imported only. Project paths, `open_model` /
  `new_model` / `save_model`, shapes (`box`, `cyl_y`, `cyl_z`, `fuse`,
  `cut`), `place` / `write_stl` for print orientation and export, `grams`,
  `check`, `solid`, `summary`. This project's own copy: projects never
  import each other.
- `build/`: the generated `.FCStd` model and `weights.json` (the last
  build's options, part weights and failed checks), not in git.
  `stl/parts/`: the lamp. `stl/tests/`: the coupons.
- `options.toml`: overrides for the defaults in `lamp.py` (any parameter
  name, and `ROWS`). Keep it empty in git unless the user chose options:
  the committed STLs are built from it.
- `planner/`: `server.py` (standard library HTTP server on 127.0.0.1:
  serves the page, writes `options.toml`, runs `mise run build`) and
  `index.html` (the page: its option list maps choices to parameters, and
  its filament estimate is calibrated by hand on builds). When you add an
  option to `lamp.py`, add it to `OPTS` in `index.html` too.

## Running the scripts

- Scripts run inside the FreeCAD GUI (FreeCAD 1.1, macOS) with the MCP
  addon's RPC server started. Build with mise from `stoplight-lamp/`:
  `mise run build` (both steps take a few seconds), `mise run lamp`,
  `mise run export`.
- Run builds through mise or `python3 ../tools/fc.py models/<script>.py`,
  not MCP `execute_code`: `fc.py` locks and exits non-zero on a failed
  check. Use `execute_code` only to inspect, with `include_screenshot:
  false` unless you need to see the model.
- `models/lamp.py` holds every default and `options.toml` overrides them;
  the Params sheet only displays the values used. When you add an input to
  a script, add it to that task's `sources` in `mise.toml`.
- Test an option set without the planner: write it to `options.toml`,
  run `python3 ../tools/fc.py models/lamp.py`, then put the file back and
  run `mise run build`.

## Verifying a change

Each script ends with `<script>: ALL CHECKS PASS` or lists the failed
checks. `lamp.py` also prints how far the LEDs reach, the room behind the
LED plate and the filament weights: update the README when they change.

## Conventions

- Units mm. X across, Y from the front face (y=0) to the back, Z up from
  the section's bottom. Section k sits at z = k * SectionH in `Assembly`.
  Each backplate piece is built in its own section's coordinates.
- Side walls are `WallPerims` thick; top and bottom walls are `JointPerims`
  (they carry the joints). The middle section's cavity (`CAVITY_MID`) sets
  the LED plate's outline, so one plate fits all three sections.
- `ROWS` must match `Layout::PRINTED` in the lab-rusty-chip firmware
  (`crates/stoplight-lamp-logic/src/pixels.rs`): change both together.
- Print orientation is set in `export.py`: sections, lenses, diffusers
  and the joint coupon front face down; backplates back face down; LED
  plates with the channels and tube up; lens doors on the ring's back.
- `images/assembly.png` is a render of the assembly in color. Regenerate
  it when the look changes: color the parts in a scratch document, hide the
  navigation cube, `saveImage` on a white background and crop it.
