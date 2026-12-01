"""Build every part, place them in the desk frame, run the checks (--check), export STLs and renders."""
import os
import sys

import cadquery as cq

import plinth as pl
import slab as s


def assembly():
    sl = s.build()
    pp = pl.build()
    return {"bezel": pl.to_desk(sl["bezel"]), "back": pl.to_desk(sl["back"]),
            "plinth": pp["plinth"], "bottom_plate": pp["bottom_plate"]}


# print orientation: front face down (bezel), back face down (back cover), top down (plinth), flat (plate)
def print_parts():
    sl = s.build()
    pp = pl.build()
    bez = sl["bezel"].translate((0, 0, -s.Z_F))
    bk = sl["back"].rotate((0, 0, 0), (1, 0, 0), 180)
    bk = bk.translate((0, 0, -bk.val().BoundingBox().zmin))
    # plinth upside down: its underside cavities (weight pocket, groove, counterbores) then open upward and need no
    # support, and the visible top face gets the bed finish
    pt = pp["plinth"].rotate((0, 0, 0), (1, 0, 0), 180)
    pt = pt.translate((0, 0, -pt.val().BoundingBox().zmin))
    return {"nightstand_bezel": bez, "nightstand_back": bk, "nightstand_plinth": pt,
            "nightstand_bottom_plate": pp["bottom_plate"]}


def export(out_dir="out"):
    os.makedirs(out_dir, exist_ok=True)
    for name, part in print_parts().items():
        cq.exporters.export(part, os.path.join(out_dir, name + ".stl"), tolerance=0.05, angularTolerance=0.1)


if __name__ == "__main__":
    if "--check" in sys.argv:
        import pytest
        rc = pytest.main(["-q", os.path.join(os.path.dirname(os.path.abspath(__file__)), "tests")])
        print("all checks passed" if rc == 0 else "CHECKS FAILED")
        sys.exit(rc)
    export(sys.argv[1] if len(sys.argv) > 1 else "out")
