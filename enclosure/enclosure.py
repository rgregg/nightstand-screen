"""Build every part, place them in the desk frame, run the checks (--check), export STLs, render PNGs (--render).
--cable builds the plinth's continuous-flat-cable variant instead of the default panel-mount socket."""
import os
import sys

import cadquery as cq

import plinth as pl
import slab as s

COLORS = {"bezel": (0.22, 0.22, 0.25), "back": (0.34, 0.34, 0.38), "plinth": (0.72, 0.53, 0.34),
          "base": (0.45, 0.58, 0.70), "ribbon": (0.85, 0.25, 0.20), "lead": (0.95, 0.75, 0.15),
          "sensor": (0.15, 0.55, 0.30), "port": (0.6, 0.6, 0.6)}


def assembly():
    sl = s.build()
    pp = pl.build()
    return {"bezel": pl.to_desk(sl["bezel"]), "back": pl.to_desk(sl["back"]),
            "plinth": pp["plinth"], "base": pp["base"]}


# print orientation: front face down (bezel), back face down (back cover), top down (plinth body), base underside down
def print_parts():
    sl = s.build()
    pp = pl.build()
    bez = sl["bezel"].translate((0, 0, -s.Z_F))
    bk = sl["back"].rotate((0, 0, 0), (1, 0, 0), 180)
    bk = bk.translate((0, 0, -bk.val().BoundingBox().zmin))
    # body upside down: the rebate and every cavity then open upward and need no support, and the visible top face
    # gets the bed finish
    pt = pp["plinth"].rotate((0, 0, 0), (1, 0, 0), 180)
    pt = pt.translate((0, 0, -pt.val().BoundingBox().zmin))
    return {"nightstand_bezel": bez, "nightstand_back": bk, "nightstand_plinth": pt,
            "nightstand_plinth_base": pp["base"]}


def export(out_dir="out"):
    os.makedirs(out_dir, exist_ok=True)
    tag = "" if pl.REAR_EXIT == "port" else "_cable"
    for name, part in print_parts().items():
        if tag and not name.startswith("nightstand_plinth"):
            continue                                    # the slab doesn't change with the rear exit
        cq.exporters.export(part, os.path.join(out_dir, name + tag + ".stl"), tolerance=0.05,
                            angularTolerance=0.1)


def cables():
    """Stand-ins for the parts inside the plinth (desk frame), for the cutaway render."""
    gx = pl.groove_x()
    rib = pl.to_desk(s.ribbon_path())
    xc = s.RIB_XC
    down = pl._board_box(xc - s.RIBBON_W / 2, xc + s.RIBBON_W / 2, s.TONGUE_Y0 - 60.0, s.TONGUE_Y0,
                         s.RIB_Z0, s.RIB_Z0 + s.RIBBON_T).intersect(pl._box(-200, 200, -200, 200, pl.BASE_T, 200))
    z = pl.BASE_T + 0.2
    if pl.REAR_EXIT == "cable":
        # straight runs either side of the strain-relief wave (the wave itself isn't modelled)
        y0, y1, _ = pl.sr_zone()
        out = pl._box(gx - s.RIBBON_W / 2, gx + s.RIBBON_W / 2, pl.TUN_Y0 + 6, y0, z, z + s.RIBBON_T).union(
            pl._box(gx - s.RIBBON_W / 2, gx + s.RIBBON_W / 2, y1, pl.P_D1 + 6, z, z + s.RIBBON_T))
    else:
        # the socket's round cable, from the passage foot back to the overmold (spare length coils in the slack bay)
        r = pl.PORT_CABLE_D / 2
        out = pl._box(pl.PORT_X - r, pl.PORT_X + r, pl.TUN_Y0 + 6, pl.port_y0(), pl.BASE_T, pl.BASE_T + 2 * r)
    lf = pl.lead_foot()
    by = sum(pl.LEAD_BAND_Y) / 2
    lead = pl._box(pl.SENS_BOARD[0] / 2 - 4, lf.x + 1.5, by - 1.5, by + 1.5, z, z + 2.0)
    parts = {"ribbon": rib.union(down).union(out), "lead": lead, "sensor": pl.sensor_board_box()}
    if pl.REAR_EXIT == "port":
        parts["port"] = pl.port_box()
    return parts


def render_all(out_dir="out"):
    import render as r
    os.makedirs(out_dir, exist_ok=True)
    a = assembly()
    tag = "" if pl.REAR_EXIT == "port" else "_cable"
    r.render_assembly(a, COLORS, os.path.join(out_dir, f"plinth_assembled{tag}.png"),
                      views=((20, -115, "front 3/4"), (25, 60, "back 3/4"), (-55, -60, "underside")),
                      title="Nightstand: slab on the two-piece plinth")
    up = cq.Vector(*pl.desk_dir((0, 1, 0)))
    ex = {"bezel": a["bezel"].translate(up * 45 + cq.Vector(0, 0, 0)), "back": a["back"].translate(up * 45),
          "plinth": a["plinth"], "base": a["base"].translate((0, 0, -35))}
    ex.update({k: v.translate((0, 0, -18)) for k, v in cables().items() if k != "ribbon"})
    r.render_assembly(ex, COLORS, os.path.join(out_dir, f"plinth_exploded{tag}.png"),
                      views=((15, -115, "exploded, front 3/4"), (-30, -60, "exploded, from below")),
                      title="Exploded: slab lifts off the tongue slot, base drops from the body (sensor, lead shown)")
    # cutaways: plinth body only, sliced so the cable runs show
    cx = pl.PORT_X if pl.REAR_EXIT == "port" else pl.groove_x()
    cab = cables()
    keep_x = pl._box(-200, cx, -200, 200, -200, 200)
    cut = {"plinth": a["plinth"].intersect(keep_x), "base": a["base"].intersect(keep_x)}
    cut.update({k: v.intersect(keep_x) for k, v in cab.items() if v.intersect(keep_x).solids().size()})
    keep_z = pl._box(-200, 200, -200, 200, -200, pl.BASE_T + 2.5)
    plan = {"plinth": a["plinth"].intersect(keep_z), "base": a["base"]}
    plan.update(cab)
    plan["ribbon"] = plan["ribbon"].intersect(pl._box(-200, 200, -200, 200, -200, 12))
    r.render_assembly(cut, COLORS, os.path.join(out_dir, f"plinth_cutaway{tag}.png"),
                      views=((8, 0, "cut along the ribbon run, seen from the right"),),
                      title="Cutaway: passage, tunnel and rear exit")
    r.render_assembly(plan, COLORS, os.path.join(out_dir, f"plinth_layout{tag}.png"),
                      views=((90, -90, "plan, body cut 2.5 mm above the base"), (40, -120, "3/4")),
                      title="Layout inside the plinth: ribbon (red), lead (yellow), sensor (green), base (blue)")
    # sensor close-up: the front wall + pocket, with the board in its guides
    near = a["plinth"].intersect(pl._box(-25, 25, pl.P_D0 - 1, pl.P_D0 + 17, 0, 24))
    r.render_assembly({"plinth": near, "sensor": pl.sensor_board_box()}, COLORS,
                      os.path.join(out_dir, f"plinth_sensor{tag}.png"),
                      views=((10, -90, "front: window on the sensing element"), (-35, -60, "from behind, base off")),
                      title="Sensor pocket, guides and window")
    pp = print_parts()
    for name in ("nightstand_plinth", "nightstand_plinth_base"):
        r.render(pp[name], os.path.join(out_dir, f"{name}{tag}_print.png"),
                 views=((35, -60, "as printed, 3/4"), (90, -90, "as printed, top")),
                 title=f"{name}: print orientation (bed at Z = 0)")


if __name__ == "__main__":
    if "--check" in sys.argv:
        import pytest
        rc = pytest.main(["-q", os.path.join(os.path.dirname(os.path.abspath(__file__)), "tests")])
        print("all checks passed" if rc == 0 else "CHECKS FAILED")
        sys.exit(rc)
    if "--cable" in sys.argv:
        pl.REAR_EXIT = "cable"
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    out = args[0] if args else "out"
    if "--render" in sys.argv:
        render_all(out)
    else:
        export(out)
