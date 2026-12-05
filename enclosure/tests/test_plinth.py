"""Two-piece plinth: the base fits and is held, every cable and part is enclosed, both rear exits work."""
import math
import os
import sys

import cadquery as cq
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import enclosure as e  # noqa: E402
import hardware as hw  # noqa: E402
import plinth as pl  # noqa: E402
import slab as s  # noqa: E402


@pytest.fixture(scope="module")
def asm():
    return e.assembly()


@pytest.fixture(scope="module", params=["port", "cable"])
def mode_parts(request):
    prev = pl.REAR_EXIT
    pl.REAR_EXIT = request.param
    try:
        yield request.param, pl.build()
    finally:
        pl.REAR_EXIT = prev


def vol(a, c):
    i = a.intersect(c)
    return i.val().Volume() if i.solids().size() else 0.0


def inside(part, v):
    return part.val().isInside(v)


def test_base_fills_rebate_flush(asm):
    body, base = asm["plinth"], asm["base"]
    assert abs(base.val().BoundingBox().zmin) < 1e-6 and abs(body.val().BoundingBox().zmin) < 1e-6
    x0, x1, y0, y1 = pl.rebate()
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    for edge, inward in ((cq.Vector(xm, y0, 0), cq.Vector(0, 1, 0)), (cq.Vector(xm, y1, 0), cq.Vector(0, -1, 0)),
                         (cq.Vector(x0, ym, 0), cq.Vector(1, 0, 0)), (cq.Vector(x1, ym, 0), cq.Vector(-1, 0, 0))):
        p = edge + cq.Vector(0, 0, pl.BASE_T / 2)
        if pl.REAR_EXIT == "cable" and edge.y == y1:
            p = p + cq.Vector(-20.0, 0, 0)                         # beside the cable tab
        assert inside(body, p - inward * 0.5)                      # rim outside the rebate edge
        assert not inside(base, p + inward * (pl.BASE_CLR / 2))    # gap
        assert inside(base, p + inward * (pl.BASE_CLR + 0.5))      # base inside it
    # the base's top face bears on the body's rebate ceiling (solid just above it away from cavities)
    assert inside(body, cq.Vector(-30.0, -20.0, pl.BASE_T + 0.3))


def test_base_screws(asm):
    body, base = asm["plinth"], asm["base"]
    hc, dc, c, lay = pl.BS_CBORE_H, pl.BS_CBORE_D, pl.BS_CLR_D, hw.BRIDGE_LAYER
    # button head fits its counterbore, sits below the underside, and has >= 2 mm of base plastic under it
    assert dc >= hw.BH_HEAD_D + 0.4 and hw.BH_HEAD_H < hc <= hw.BH_HEAD_H + 0.5
    assert pl.BASE_T - hc >= 2.0
    for x, y in pl.BASE_SCREWS:
        # flat counterbore open at the underside, round, with a flat floor (the bridge layers) at BS_CBORE_H
        for k in range(8):
            a = 2 * math.pi * k / 8
            r = dc / 2 - 0.2
            assert not inside(base, cq.Vector(x + r * math.cos(a), y + r * math.sin(a), hc - 0.1))
            if abs(r * math.sin(a)) > c / 2 + 0.1:                                             # off the bridge slot
                assert inside(base, cq.Vector(x + r * math.cos(a), y + r * math.sin(a), hc + 0.1))     # head seat
        # the counterbore keeps >= 1 mm of base round it (the side screws get a lug that reaches into the rim)
        for k in range(16):
            a = 2 * math.pi * k / 16
            for rr in (dc / 2 + 0.2, dc / 2 + pl.BS_LUG_WALL - 0.2):
                assert inside(base, cq.Vector(x + rr * math.cos(a), y + rr * math.sin(a), pl.BED_CH + 0.2)), (x, y, k)
            # ... and the rim round a lug keeps >= 1.2 mm of wall to the outside
            rr = pl.lug_r() + pl.BASE_CLR + 0.2
            px, py = x + rr * math.cos(a), y + rr * math.sin(a)
            if not inside(base, cq.Vector(px, py, 0.3)):
                assert inside(body, cq.Vector(px, py, 1.0)), (x, y, k)
    for x, y in pl.lug_screws():
        assert pl.P_W / 2 - abs(x) - pl.lug_r() - pl.BASE_CLR >= 1.2
        # stacked bridges: layer 1 leaves a slot (clearance width, along X), layer 2 a square, then the round hole
        z1, z2 = hc + lay / 2, hc + 1.5 * lay
        assert not inside(base, cq.Vector(x + dc / 2 - 0.3, y, z1))       # slot runs the counterbore's width
        assert inside(base, cq.Vector(x, y + c / 2 + 0.2, z1))            # strips either side of it
        assert not inside(base, cq.Vector(x + c / 2 - 0.1, y + c / 2 - 0.1, z2))   # square corner
        assert inside(base, cq.Vector(x + c / 2 + 0.2, y, z2))
        assert inside(base, cq.Vector(x + c / 2 - 0.05, y + c / 2 - 0.05, z2 + lay))   # round above it
        assert inside(base, cq.Vector(x + c / 2 + 0.3, y, pl.BASE_T - 0.3))
        assert not inside(base, cq.Vector(x, y, pl.BASE_T - 0.3))
        # insert hole (4.6 x 6.5 for a 5 mm OD x 6 insert), then the tip relief, then solid
        assert abs(pl.BS_INSERT_D - (hw.INSERT_OD - 0.4)) < 1e-9 and abs(pl.BS_INSERT_L - (hw.INSERT_LEN + 0.5)) < 1e-9
        assert not inside(body, cq.Vector(x + pl.BS_INSERT_D / 2 - 0.1, y, pl.BASE_T + pl.BS_INSERT_L - 0.2))
        assert inside(body, cq.Vector(x + pl.BS_INSERT_D / 2 - 0.1, y, pl.BASE_T + pl.BS_INSERT_L + 0.2))
        z_relief = pl.BASE_T + pl.BS_INSERT_L + hw.TIP_RELIEF_L
        assert not inside(body, cq.Vector(x, y, z_relief - 0.2))
        assert inside(body, cq.Vector(x, y, z_relief + 0.5))
        # >= 1.5 mm of plastic round the insert hole over its depth, and round the relief
        r = pl.BS_INSERT_D / 2 + pl.INSERT_WALL
        for k in range(16):
            a = 2 * math.pi * k / 16
            for z in (pl.BASE_T + 0.5, pl.BASE_T + pl.BS_INSERT_L / 2, pl.BASE_T + pl.BS_INSERT_L, z_relief):
                assert inside(body, cq.Vector(x + r * math.cos(a), y + r * math.sin(a), z)), (x, y, k, z)
        # clear of the feet
        for fx, fy in pl.feet():
            assert math.hypot(fx - x, fy - y) >= pl.FOOT_D / 2 + dc / 2 + 0.5


def test_base_inserts_both_modes(mode_parts):
    # >= 1.5 mm of plastic round every base insert hole and tip relief, with either rear exit
    _, parts = mode_parts
    body, base = parts["plinth"], parts["base"]
    r = pl.BS_INSERT_D / 2 + pl.INSERT_WALL
    for x, y in pl.BASE_SCREWS:
        for k in range(24):
            a = 2 * math.pi * k / 24
            for z in (pl.BASE_T + 0.3, pl.BASE_T + 3.0, pl.BASE_T + pl.BS_INSERT_L,
                      pl.BASE_T + pl.BS_INSERT_L + hw.TIP_RELIEF_L):
                assert inside(body, cq.Vector(x + r * math.cos(a), y + r * math.sin(a), z)), (x, y, k, z)
        # the counterbore is cut in the base in both modes
        assert not inside(base, cq.Vector(x + pl.BS_CBORE_D / 2 - 0.2, y + 0.0, 1.0))


def test_base_screw_length():
    # M3 x BS_L button head: the head seats at BS_CBORE_H. The screw passes the base, runs through the whole insert
    # (full thread engagement) and stops >= 0.5 mm short of the end of the tip relief (never bottoms out).
    tip = pl.BS_CBORE_H + pl.BS_L
    insert_end = pl.BASE_T + hw.INSERT_LEN                   # insert pressed flush with the body's rebate face
    hole_end = pl.BASE_T + pl.BS_INSERT_L + hw.TIP_RELIEF_L
    assert tip >= insert_end + 0.5, (tip, insert_end)
    assert tip <= hole_end - 0.5, (tip, hole_end)
    assert pl.BS_L in (6.0, 8.0, 10.0, 12.0, 16.0)            # a stock ISO 7380 length


def test_underside_closed(mode_parts):
    # 0.5 mm below the base top (above the foot recesses and countersinks), the whole footprint is body or base,
    # except the screw holes (filled by the screws)
    _, parts = mode_parts
    body, base = parts["plinth"], parts["base"]
    z = pl.BASE_T - 0.5
    bad = []
    for i in range(0, 35):
        x = -pl.P_W / 2 + 1.0 + i * (pl.P_W - 2.0) / 34
        for j in range(0, 31):
            y = pl.P_D0 + 1.0 + j * (pl.P_D1 - pl.P_D0 - 2.0) / 30
            if any(math.hypot(x - sx, y - sy) < pl.BS_CLR_D / 2 + 0.3 for sx, sy in pl.BASE_SCREWS):
                continue
            # outside the rounded corners
            cx, cy = abs(x) - (pl.P_W / 2 - pl.P_R), min(y - pl.P_D0 - pl.P_R, pl.P_D1 - pl.P_R - y)
            if cx > 0 and cy < 0 and math.hypot(cx, cy) > pl.P_R - 1.0:
                continue
            v = cq.Vector(x, y, z)
            if not (inside(body, v) or inside(base, v)):
                bad.append((round(x, 1), round(y, 1)))
    # the gap round the base is BASE_CLR wide: allow samples that land in it
    x0, x1, y0, y1 = pl.rebate()
    gx = pl.groove_x()
    tab_x = (gx - s.RIBBON_W / 2 - pl.EXIT_CLR, gx + s.RIBBON_W / 2 + pl.EXIT_CLR)
    bad = [p for p in bad if not any(abs(math.hypot(p[0] - lx, p[1] - ly) - pl.lug_r()) < pl.BASE_CLR + 0.3
                                     for lx, ly in pl.lug_screws())]
    bad = [p for p in bad if min(abs(p[0] - x0), abs(p[0] - x1), abs(p[1] - y0), abs(p[1] - y1)) > pl.BASE_CLR + 0.3
           and not (p[1] > y1 and min(abs(p[0] - tab_x[0]), abs(p[0] - tab_x[1])) < pl.BASE_CLR + 0.3)]
    assert not bad, bad


def test_walls_closed(mode_parts):
    # 0.4 mm inside each outer wall, from the desk up to below the slab's notch, everything is solid except the
    # sensor window and the rear exit
    mode, parts = mode_parts
    body, base = parts["plinth"], parts["base"]
    zc = pl.BASE_T + pl.PORT_FLANGE[1] / 2
    gx = pl.groove_x()
    z_top = 20.0
    pts = []
    for k in range(0, 33):
        x = -pl.P_W / 2 + pl.P_R + k * (pl.P_W - 2 * pl.P_R) / 32
        for z in [0.5 + 1.5 * i for i in range(int((z_top - 0.5) / 1.5) + 1)]:
            pts.append(("front", cq.Vector(x, pl.P_D0 + 0.4, z)))
            pts.append(("back", cq.Vector(x, pl.P_D1 - 0.4, z)))
    for k in range(0, 29):
        y = pl.P_D0 + pl.P_R + k * (pl.P_D1 - pl.P_D0 - 2 * pl.P_R) / 28
        for z in [0.5 + 1.5 * i for i in range(int((z_top - 0.5) / 1.5) + 1)]:
            pts.append(("left", cq.Vector(-pl.P_W / 2 + 0.4, y, z)))
            pts.append(("right", cq.Vector(pl.P_W / 2 - 0.4, y, z)))
    bad = []
    for side, v in pts:
        if inside(body, v) or inside(base, v):
            continue
        if side == "front" and math.hypot(v.x - pl.SENS_WIN_X, v.z - pl.SENS_WIN_Z) <= pl.SENS_WIN_D / 2 + 0.1:
            continue
        if side == "back" and mode == "cable" and abs(v.x - gx) <= s.RIBBON_W / 2 + pl.EXIT_CLR + 0.1 and \
                v.z <= pl.BASE_T + s.RIBBON_T + 0.4 + 0.1:
            continue
        if side == "back" and mode == "port" and abs(v.x - pl.PORT_X) <= pl.PORT_OPEN[0] / 2 + 0.1 and \
                abs(v.z - zc) <= pl.PORT_OPEN[1] / 2 + 0.1:
            continue
        if abs(v.z - pl.BASE_T) < 0.6 and (abs(abs(v.x) - (pl.P_W / 2 - pl.RIM)) < 0.6 or
                                          min(abs(v.y - pl.P_D0 - pl.RIM), abs(v.y - pl.P_D1 + pl.RIM)) < 0.6):
            continue
        bad.append((side, round(v.x, 1), round(v.y, 1), round(v.z, 1)))
    assert not bad, bad


def test_slot_and_passage_covered_by_tongue(asm):
    # looking down the slot, the passage is under the tongue: points just above the passage top are tongue
    back = asm["back"]
    for x in (s.CHAN_X0 - pl.PASS_CLR + 0.5, (s.CHAN_X0 + s.CHAN_X1) / 2, s.CHAN_X1 + pl.PASS_CLR - 0.5):
        for z in (s.TONGUE_Z1 - 0.5, (s.CHAN_Z1 + s.TONGUE_Z1) / 2):
            assert inside(back, pl.to_desk_pt((x, s.TONGUE_Y0 + 0.5, z)))
    # the passage passes a USB-C plug head (overmold up to 12.5 x 8)
    assert s.CHAN_X1 - s.CHAN_X0 + 2 * pl.PASS_CLR >= 13.0
    assert s.TONGUE_Z1 - s.TONGUE_Z0 + 2 * pl.SLOT_CLR >= 8.0


def test_sensor_board_captured(asm):
    body, base = asm["plinth"], asm["base"]
    board = pl.sensor_board_box()
    assert vol(board, body) < 0.01 and vol(board, base) < 0.01
    w, h, t = pl.SENS_BOARD
    gy = pl.SENS_Y0 + pl.SENS_GAP
    zm = pl.BASE_T + h / 2
    for sx in (-1, 1):
        x = sx * (w / 2 - 0.4)                                           # the guides hold the board's edges
        c = pl.SENS_CLR
        assert inside(body, cq.Vector(x, gy - c - 0.4, zm))
        assert inside(body, cq.Vector(x, gy + t + c + 0.4, zm))
        assert inside(body, cq.Vector(sx * (w / 2 + c + 0.4), gy + t / 2, zm))
        assert not inside(body, cq.Vector(sx * (w / 2 + c - 0.1), gy + t / 2, zm))      # clearance at the edge
    assert inside(base, cq.Vector(0, gy + t / 2, pl.BASE_T - 0.3))      # base under its bottom edge
    assert pl.SENS_Z1 - (pl.BASE_T + h) <= 1.0                          # little room to rattle up
    # final photo numbers (Ryan, 2026-12-04): element 9.75 from the left edge and 8.3 up; standard 1.6 PCB
    assert abs(w / 2 + pl.SENS_ELEM_DX - 9.75) < 1e-9 and abs(pl.SENS_ELEM_DZ - 8.3) < 1e-9 and t == 1.6
    # the window is centred on the sensing element and covers it within +-SENS_ELEM_TOL
    assert abs(pl.SENS_WIN_Z - (pl.BASE_T + pl.SENS_ELEM_DZ)) < 1e-6
    assert abs(pl.SENS_WIN_X - pl.SENS_ELEM_DX) < 1e-6
    assert pl.SENS_WIN_D / 2 >= pl.SENS_ELEM_TOL + 0.5
    assert abs(pl.SENS_ELEM_DX) + pl.SENS_WIN_D / 2 < w / 2 - pl.SENS_LIP        # window inside the open pocket
    assert pl.SENS_WIN_D / 2 < pl.SENS_ELEM_DZ < h - pl.SENS_WIN_D / 2
    # the tallest top-side parts clear the front wall; the lead band meets the header row at the bottom edge
    assert pl.SENS_GAP >= pl.SENS_PART_H + 0.3
    assert pl.LEAD_GROOVE_H >= pl.SENS_HEADER_Z + 0.5
    # room behind the board for the wires to bend away from the header
    assert pl.SENS_POCKET_D - pl.SENS_GAP - t - pl.SENS_CLR >= 6.0
    # the window is open through the front wall to the chip
    assert not inside(body, cq.Vector(pl.SENS_WIN_X, pl.P_D0 + pl.FRONT_WALL / 2, pl.SENS_WIN_Z))


def test_sensor_guides_clear_parts(asm):
    # the guides grip only the PCB edge and the bare back face: on the parts side they overlap <= 0.8 mm, clear of the
    # left-edge capacitors (1.3 in) and the right-edge resistor network (2.7 in), over the board's whole height
    body = asm["plinth"]
    w, h, t = pl.SENS_BOARD
    gy = pl.SENS_Y0 + pl.SENS_GAP
    left_in, right_in = pl.SENS_PARTS_IN
    assert pl.SENS_LIP <= 0.8
    assert pl.SENS_LIP <= min(left_in, right_in) - 0.3
    for z in [pl.BASE_T + 0.3 + k * (h - 0.6) / 10 for k in range(11)]:
        for yy in (gy - 0.1, gy - pl.SENS_PART_H, pl.SENS_Y0 + 0.1):                 # the parts' height, in front
            # nothing in front of the board from SENS_LIP in from each edge
            assert not inside(body, cq.Vector(-w / 2 + pl.SENS_LIP + 0.05, yy, z)), z
            assert not inside(body, cq.Vector(w / 2 - pl.SENS_LIP - 0.05, yy, z)), z
        # the lip itself is there, so the board is held in front
        assert inside(body, cq.Vector(-w / 2 + pl.SENS_LIP - 0.2, gy - pl.SENS_CLR - 0.2, z))
        assert inside(body, cq.Vector(w / 2 - pl.SENS_LIP + 0.2, gy - pl.SENS_CLR - 0.2, z))
        # behind the board the guides overlap the bare back face by SENS_LEDGE
        assert inside(body, cq.Vector(-w / 2 + pl.SENS_LEDGE - 0.2, gy + t + pl.SENS_CLR + 0.2, z))
        assert inside(body, cq.Vector(w / 2 - pl.SENS_LEDGE + 0.2, gy + t + pl.SENS_CLR + 0.2, z))


def test_port_socket(asm):
    # the default build is the panel-mount socket
    with open(pl.__file__) as f:
        assert 'REAR_EXIT = "port"' in f.read()
    body, base = asm["plinth"], asm["base"]
    port = pl.port_box()
    assert vol(port, body) < 0.01 and vol(port, base) < 0.01
    fw, fh, ft = pl.PORT_FLANGE
    bw, bh, bl = pl.PORT_BODY
    zc = pl.BASE_T + fh / 2
    y1 = pl.P_D1 - pl.PORT_WALL
    # the flange is held both ways in Y: back wall in front of it, slot wall behind it (outside the overmold)
    for x in (pl.PORT_X - fw / 2 + 1.0, pl.PORT_X + fw / 2 - 1.0):
        assert inside(body, cq.Vector(x, y1 + 0.3, zc + fh / 2 - 0.5))           # wall in front
        assert inside(body, cq.Vector(x, y1 - ft - pl.PORT_CLR - 0.5, zc))       # slot wall behind
    assert inside(body, cq.Vector(pl.PORT_X, y1 - 1.0, zc + fh / 2 + pl.PORT_CLR + 0.5))   # roof over the slot
    assert inside(body, cq.Vector(pl.PORT_X, y1 - 0.5, pl.BASE_T - 0.3))                    # rim under the front
    assert inside(base, cq.Vector(pl.PORT_X, y1 - ft + 0.3, pl.BASE_T - 0.3))               # base under the back
    # the plug's overmold fits the opening and the socket face sits right behind it
    assert pl.PORT_OPEN[0] >= 12.5 and pl.PORT_OPEN[1] >= 7.0
    assert not inside(body, cq.Vector(pl.PORT_X, pl.P_D1 - 0.3, zc))
    assert pl.PORT_WALL <= 2.0
    # the opening sits on flat back face (clear of the base seam and the top fillet)
    assert zc - pl.PORT_OPEN[1] / 2 >= pl.BASE_T + 0.5
    assert zc + fh / 2 + pl.PORT_CLR <= pl.P_H - pl.P_R - 1.0
    # flange keeps >= 2.5 mm of side wall; base inserts clear of the slot and overmold pocket
    assert pl.P_W / 2 - (pl.PORT_X + fw / 2 + pl.PORT_CLR) >= 2.5
    for x, y in pl.BASE_SCREWS:
        r = pl.BS_INSERT_D / 2 + pl.INSERT_WALL
        assert not (abs(x - pl.PORT_X) < fw / 2 + r and y > y1 - ft - r), (x, y)
        assert not (abs(x - pl.PORT_X) < bw / 2 + r and y > pl.port_y0() - r), (x, y)


def test_print_orientation():
    pp = e.print_parts()
    body, base = pp["nightstand_plinth"], pp["nightstand_plinth_base"]
    for part in (body, base):
        bb = part.val().BoundingBox()
        assert abs(bb.zmin) < 1e-6
        assert bb.xlen <= 220 and bb.ylen <= 220 and bb.zlen <= 250      # fits a 220 x 220 bed with room
    # body prints on its top face (flat, at the bed): the top face's centre point touches the bed
    assert inside(body, cq.Vector(-40.0, -pl.P_D1 + 10.0, 0.3))
    # base prints on its underside
    assert inside(base, cq.Vector(-20.0, 20.0, 0.3))
