import os, sys
import cadquery as cq
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import board as b  # noqa: E402
import slab as s  # noqa: E402


@pytest.fixture(scope="module")
def parts():
    return s.build()


def inside(part, x, y, z):
    return part.val().isInside(cq.Vector(x, y, z))


def overlap(a, c):
    return a.intersect(c).val().Volume() if a.intersect(c).solids().size() else 0.0


def test_slab_thin_enough():
    assert s.SLAB_T <= 22.0


def test_parts_do_not_overlap(parts):
    assert overlap(parts["bezel"], parts["back"]) < 0.01


def test_lap_joint_engages(parts):
    # the bezel lip covers the back cover's inset wall from outside
    y = s.OCY
    assert inside(parts["bezel"], s.OX0 + s.LIP_T / 2, y, s.Z_SPLIT + s.LIP_H / 2)
    assert inside(parts["back"], s.OX0 + s.LIP_T + s.LIP_CLR + 0.3, y, s.Z_SPLIT + s.LIP_H / 2)


def test_button_tabs_clearance(parts):
    for y0, y1 in (b.BOOT_Y, b.RST_Y):
        cx, cy = sum(b.SW_X) / 2, (y0 + y1) / 2 + 1.5      # beside the pinhole
        gap = s.Z_BI - b.SW_H
        assert abs(gap - 0.5) <= 0.1
        assert inside(parts["back"], cx, cy, s.Z_BI + 0.1)          # tab material over the switch
        assert not inside(parts["back"], cx, cy, b.SW_H + 0.05)     # nothing touching the switch
        # the tab is free on three sides: slot beside it
        assert not inside(parts["back"], cx - s.TAB_W / 2 - s.TAB_SLOT / 2, cy, s.Z_BI + 1.0)


def test_screws_bite(parts):
    for x, y in s.BOSSES:
        tip = s.HEAD_SEAT - s.SCREW_L
        bite = s.Z_SPLIT - tip
        assert bite >= 4.5, bite
        assert tip >= s.Z_F + s.SKIN - 1e-6                     # never pokes through the front face
        assert inside(parts["bezel"], x + s.PILOT_D / 2 + 0.6, y, s.Z_SPLIT - 1.0)   # boss wall around the pilot
        assert not inside(parts["bezel"], x, y, tip + 0.2)                            # pilot reaches the tip


def test_screw_bosses_clear_board_and_ribbon(parts):
    pcb = s._box(-s.CLR, b.PCB_W + s.CLR, -s.CLR, b.PCB_H + s.CLR, b.Z_PCB_FRONT, 0)
    rib = s.ribbon_path()
    for x, y in s.BOSSES:
        boss = s._cyl(x, y, s.BOSS_D, s.Z_F, s.Z_BI)
        assert overlap(boss, pcb) < 0.01
        assert overlap(boss, rib) < 0.01


def test_side_plug_clearance():
    assert s.SIDE_BAY >= 8.0 + s.CLR


def test_usb_plug_head_and_ribbon_fit(parts):
    rib = s.ribbon_path()
    assert overlap(rib, parts["bezel"]) < 0.01
    assert overlap(rib, parts["back"]) < 0.01


def test_insert_holes_in_tongue(parts):
    for x in s.INSERT_X:
        xr = x + s.INSERT_D / 2 - 0.1                                                     # outside the tip relief
        assert not inside(parts["back"], xr, s.TONGUE_Y0 + s.INSERT_L - 0.3, s.INSERT_Z)  # hole
        assert inside(parts["back"], xr, s.TONGUE_Y0 + s.INSERT_L + 0.3, s.INSERT_Z)      # its floor
        # >= 2 mm of wall around the 4 mm hole in z
        assert (s.INSERT_Z - s.INSERT_D / 2) - s.TONGUE_Z0 >= 2.0
        assert s.TONGUE_Z1 - (s.INSERT_Z + s.INSERT_D / 2) >= 2.0
        assert min(abs(x - s.CHAN_X0), abs(x - s.CHAN_X1)) - s.INSERT_D / 2 >= 2.0


def test_board_clamped(parts):
    # back-cover posts touch the PCB back face around each hole; standoffs touch the front
    for x, y in b.hole_centers():
        assert inside(parts["back"], x + 2.4, y, 0.1)
        assert inside(parts["bezel"], x + 2.4, y, b.Z_PCB_FRONT - 0.1)


def test_p4_plug_and_lead_clear(parts):
    env = s.p4_plug()
    assert overlap(env, parts["bezel"]) < 0.01
    assert overlap(env, parts["back"]) < 0.01
    for x, y in s.BOSSES:
        assert overlap(env, s._cyl(x, y, s.BOSS_D, s.Z_F, s.Z_BI)) < 0.01


def test_tongue_channel_open_at_front(parts):
    # the cables drop into the tongue's channel from its front face as the back cover goes on (no plug threads
    # through a closed tunnel); the tongue keeps solid either side of it for the inserts
    y = s.TONGUE_Y0 + s.TONGUE_D / 2
    xc = (s.CHAN_X0 + s.CHAN_X1) / 2
    assert s.TONGUE_CHAN_OPEN
    assert not inside(parts["back"], xc, y, s.TONGUE_Z0 + 0.3)
    assert not inside(parts["back"], xc, y, s.CHAN_Z1 - 0.3)
    assert inside(parts["back"], s.CHAN_X0 - 1.0, y, s.TONGUE_Z0 + 0.5)
    assert inside(parts["back"], s.CHAN_X1 + 1.0, y, s.TONGUE_Z0 + 0.5)
    assert inside(parts["back"], xc, y, s.CHAN_Z1 + 0.5)            # back of the channel stays closed
