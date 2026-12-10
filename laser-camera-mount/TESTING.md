# Laser camera mount test prints

Print these before the mast, in this order. Use the slicer settings you
will use for the mast: fits depend on them.

| Test | STL | Checks | If it's wrong, change |
|------|-----|--------|----------------------|
| Joint coupon | `stl/tests/cammount_joint_coupon.stl` | The coupler end slides into the tube end by hand, without forcing and without rattling. With two M3 bolts through and tightened, the joint doesn't rock | `Clr` (0.2 mm) |
| Head, with the camera | `stl/parts/cammount_head.stl` | Camera's back lies flat on the spine, its lower edge on the shelf, the folded clip hangs between the cheeks without touching. Both zip ties pass through their slots, round the body, and hold the camera still when you push it. The ties clear the lens | The camera sizes (`CamW` ... `PadD`); `ShelfL` if the shelf hits the swivel neck; `StrapX` to move the ties |

The coupon is small, and small prints can come out truer than long ones
(the top hat's long cage rails printed about 0.25 mm per side oversize while
its short test rail was true). If the first tube is tight on the coupler,
check its walls with calipers before changing `Clr`.

The head prints on its side with no supports. The cheek over the clip's
pocket bridges about 30 mm; if that sags, add supports there.

After it's installed, check the picture in Rayforge before redoing the
alignment: the front corners should be in view and the back alignment
targets (45 mm from the back edge) inside the picture. If the view is
wider or narrower than the datasheet says, set `HFov` / `VFov` and rebuild;
the tilt follows.
