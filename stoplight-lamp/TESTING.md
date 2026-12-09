# Stoplight lamp test prints

Print these before the full lamp, in this order.

| Test | STL | Checks | If it's wrong, change |
|------|-----|--------|----------------------|
| Lens and diffuser coupons | `stl/tests/lamp_lens_coupons.stl` in the lens filament, `stl/tests/lamp_diffuser_coupons.stl` in the diffuser filament | Stack each lens coupon on each diffuser coupon over a lit strip: which pair glows evenly, shows the rings, but still looks grey when off. Lens notches: 1 = 0.6 mm, 2 = 0.8, 3 = 1.0, 4 = 1.2. Diffuser notches: 1 = 0.6, 2 = 1.0, 3 = 1.4 | `LensT` and `DiffT` in `models/lamp.py` (the seat follows). `RingH` 0 for a plain diffuser. If the dots still show, raise `LedGap` (and `Depth`) |
| Joint coupon | `stl/tests/lamp_joint_coupon.stl` | The tongue drops into the groove without play; an M3 nut sits in each hex recess; M3 × 8 bolts join the two halves | `Clr` for the tongue, `NutAF` for the recesses |
| One section with its LED plate, diffuser, lens, door and backplate | `lamp_section_mid_yellow.stl`, `lamp_backplate_mid.stl` and one of each small part | The LED plate slides in past the bosses and screws to the posts; the tube clamps the lens without cracking it; the strip rows and their wires pass through the notches; the inserts and screws hold; the door screws bite | `Clr` for loose or tight fits, `Crush` for the clamp, `NotchH` for the wires, `InsertD` and `PilotD` for the screws |
| Bottom section's floor and backplate | `lamp_section_bottom_green.stl`, `lamp_backplate_bottom.stl` | The barrel jack's thread and the button fit their holes; the ESP32 sits on its rails with its USB socket over the floor slot and a plug reaches it | `JackD`, `ButtonD`, `UsbW` / `UsbH`, `EspStandoff` |

Light a row of strip through the lens at the color you'll use: amber and the blue-green look different through grey than plain RGB does.
Options marked "Test print first" in the planner (`VisorT` 1.2, `PlateT` and `TubeT` 1.6) need the one-section test with them set: check the visor doesn't droop and the thinner tube still clamps the lens.
Run Rainbow for an hour on the test section and feel the back: the firmware's 2.5 A limit assumes the box stays well below where PLA softens.
