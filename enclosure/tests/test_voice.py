"""Voice plinth (plinth_voice.py): the ReSpeaker Lite, its XIAO and the speaker fit, the mics and the LED are sealed to
their holes, the speaker is clamped over its grille, every screw is reachable, and the plain plinth's checks still hold
at the new height."""
import math
import os
import sys

import cadquery as cq
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import board as b  # noqa: E402
import enclosure as e  # noqa: E402
import hardware as hw  # noqa: E402
import plinth as pl  # noqa: E402
import plinth_voice as v  # noqa: E402
import respeaker as rs  # noqa: E402
import slab as s  # noqa: E402
import test_assembly as ta  # noqa: E402
import test_plinth as tp  # noqa: E402


@pytest.fixture(scope="module")
def vx():
    """Everything in place, with plinth.py switched to the voice body for the whole module."""
    with v.voice():
        asm = e.assembly()
        asm["plinth"], asm["base"] = v.body(), v.base()
        inside_parts = v.board()
        inside_parts.update(v.speaker())
        inside_parts["plug"] = v.plug()
        inside_parts.update(v.foam())
        yield asm, inside_parts


def vol(a, c):
    i = a.intersect(c)
    return i.val().Volume() if i.solids().size() else 0.0


def inside(part, p):
    return part.val().isInside(p if isinstance(p, cq.Vector) else cq.Vector(*p))


def test_plain_plinth_untouched():
    # outside the voice context the plain plinth is as it was: 30 tall, ballast pockets, six base screws
    assert pl.P_H == 30.0 and pl.BALLAST and len(pl.BASE_SCREWS) == 6
    t = math.radians(b.TILT)
    assert pl.SLAB_BACK == pytest.approx((0.0, -16.0 + 12.6 * math.cos(t), 27.0 - 12.6 * math.sin(t)))
    with v.voice():
        assert pl.P_H == v.P_H and not pl.BALLAST
    assert pl.P_H == 30.0 and pl.BALLAST and len(pl.BASE_SCREWS) == 6


def test_size(vx):
    asm, _ = vx
    bb = asm["plinth"].val().BoundingBox()
    assert (bb.xlen, bb.ylen) == pytest.approx((pl.P_W, pl.P_D1 - pl.P_D0)) and bb.zlen == pytest.approx(v.P_H)
    assert asm["plinth"].solids().size() == 1 and asm["base"].solids().size() == 1
    # grown only by what the stack needs: floor + foam + speaker + clearance + caps + PCB + mic gap + top
    stack = v.SPK_FLOOR + v.SPK_FOAM + rs.SPK[2] + 0.5 + rs.CAP_H + rs.PCB_T + v.MIC_GAP + v.TOP_T
    assert v.P_H <= stack + 0.5


def test_nothing_collides(vx):
    asm, parts = vx
    names = list(asm)
    for i, na in enumerate(names):
        for nc in names[i + 1:]:
            assert vol(asm[na], asm[nc]) < 0.01, (na, nc)
    for n, part in list(parts.items()) + [("sensor", pl.sensor_board_box()), ("port", pl.port_box())]:
        for na in names:
            assert vol(part, asm[na]) < 0.01, (n, na)


def test_board_held(vx):
    asm, parts = vx
    body, base = asm["plinth"], asm["base"]
    xiao, xmos = v.screw_holes()
    # four standoffs bear on the mic-side face round the holes; the XMOS end's pins sit in its holes, short of the far
    # face; the base's post props the XMOS end on a bare spot
    for x, y in xiao + xmos:
        assert inside(body, (x + 1.8, y, v.Z_MIC_FACE + 0.1)) and not inside(body, (x + 1.8, y, v.Z_MIC_FACE - 0.1))
    for x, y in xmos:
        assert inside(body, (x, y, v.Z_MIC_FACE - v.PIN_L + 0.1))
        assert v.PIN_D <= rs.HOLE_D - 0.4 and v.PIN_L <= rs.PCB_T - 0.3
    px, py = v.post_xy()
    assert inside(base, (px, py, v.Z_PCB_F - 0.1)) and not inside(base, (px, py, v.Z_PCB_F + 0.1))
    assert v.POST_TIP_D / 2 <= rs.POST_SPOT_R
    # standoffs keep clear of the buttons on the mic side
    for bx, by in (v.at(rs.BTN_MUTE), v.at(rs.BTN_USR)):
        for x, y in xiao + xmos:
            dx = max(abs(bx - x) - rs.BTN[0] / 2, 0)
            dy = max(abs(by - y) - rs.BTN[1] / 2, 0)
            assert math.hypot(dx, dy) >= v.STANDOFF_D / 2 + 0.3


def test_board_screws(vx):
    asm, parts = vx
    body = asm["plinth"]
    d, length = v.BOARD_SCREW
    bite = length - rs.PCB_T
    assert 2.0 <= bite <= v.PILOT_L - 0.3 and 1.4 <= v.PILOT_D <= 1.8
    assert v.TOP_T + v.MIC_GAP - v.PILOT_L >= 0.8                              # skin over the blind pilot
    xiao, _ = v.screw_holes()
    x0, x1, y0, y1 = pl.rebate()
    for x, y in xiao:
        assert not inside(body, (x, y, v.Z_MIC_FACE + v.PILOT_L - 0.1))
        assert inside(body, (x, y, v.Z_MIC_FACE + v.PILOT_L + 0.3))
        # the head (M2 pan, 3.8) is clear of everything on the board's XMOS side
        head = pl._zcyl(x, y, 3.8, v.Z_PCB_F - 1.4, v.Z_PCB_F)
        for n, part in parts.items():
            if n.startswith(("mic", "mute", "usr", "led", "foam", "spk_cone")):
                continue
            assert vol(head, part) < 0.01, n
        # reachable from below with the base off: a 6 mm driver column straight up from the underside is clear of the
        # body and every part, and of the rim's lip by >= 1 mm
        col = pl._zcyl(x, y, 6.0, -1.0, v.Z_PCB_F - 1.5)
        assert vol(col, body) < 0.01
        for n, part in parts.items():
            assert vol(col, part) < 0.01, n
        assert min(x - x0, x1 - x, y - y0, y1 - y) >= 3.0 / 2 + 1.0


def test_mics_sealed_to_their_holes(vx):
    asm, parts = vx
    body = asm["plinth"]
    w, d, h = rs.MIC_BODY
    for x, y in v.mic_xy():
        # open from the mic up through the top
        for z in (v.Z_MIC_FACE + h + 0.2, v.Z_CEIL + 0.5, v.P_H - 0.1):
            assert not inside(body, (x, y, z))
        # collar round the hole, foam ring (compressed) between it and the PCB, both round the mic
        rc = (v.COLLAR_ID + v.COLLAR_OD) / 4
        for k in range(12):
            a = 2 * math.pi * k / 12
            assert inside(body, (x + rc * math.cos(a), y + rc * math.sin(a), v.Z_CEIL - v.COLLAR_H / 2))
        assert v.COLLAR_ID / 2 >= math.hypot(w, d) / 2 + 0.6
        assert 1.0 <= v.FOAM_T <= 1.5 and v.MIC_GAP >= h + 0.5
        # the hole is behind the slab and clear above: nothing of the slab within 40 mm straight up
        for z in range(int(v.P_H) + 1, int(v.P_H) + 40, 2):
            for n in ("bezel", "back"):
                assert not inside(asm[n], (x, y, z)), (n, z)
    # 71 apart, as the board has them
    (xa, _), (xb, _) = v.mic_xy()
    assert abs(xa - xb) == pytest.approx(71.0, abs=0.01)


def test_led_light_sealed(vx):
    asm, parts = vx
    body = asm["plinth"]
    x, y = v.led_xy()
    iw, il = v.LED_COLLAR_IN
    t = v.LED_COLLAR_WALL
    # both LEDs inside the collar
    for lx, ly in (v.at(rs.LED_RGB), v.at(rs.LED_RED)):
        assert abs(lx - x) + 0.8 <= iw / 2 and abs(ly - y) + 0.6 <= il / 2
    # a closed wall all round from 0.2 above the PCB up to the top
    assert v.LED_COLLAR_GAP <= 0.3
    zs = [v.Z_MIC_FACE + v.LED_COLLAR_GAP + 0.1, v.Z_MIC_FACE + 1.0, v.Z_CEIL - 0.1]
    for z in zs:
        for k in range(9):
            f = -0.5 + k / 8
            for px, py in ((x + f * iw, y - il / 2 - t / 2), (x + f * iw, y + il / 2 + t / 2),
                           (x - iw / 2 - t / 2, y + f * il), (x + iw / 2 + t / 2, y + f * il)):
                assert inside(body, (px, py, z)), (px, py, z)
    # the window above it (slot by default) and nowhere near the light sensor: behind the slab, which stands between
    assert v.LED_WINDOW == "slot"
    assert not inside(body, (x, y, v.P_H - 0.1))
    assert y > -1.0 and pl.SENS_Y0 < -30


def test_buttons(vx):
    asm, _ = vx
    body = asm["plinth"]
    mx, my = v.at(rs.BTN_MUTE)
    ux, uy = v.at(rs.BTN_USR)
    top_of_button = v.Z_MIC_FACE + rs.BTN[2]
    # Mute: a hole straight down to its cap, which stays below the top's face
    assert not inside(body, (mx, my, v.P_H - 0.1)) and top_of_button < v.P_H - 1.0
    assert v.MUTE_HOLE_D >= 4.0
    # Usr: covered, in a recess deep enough for it
    assert inside(body, (ux, uy, v.P_H - 0.3))
    assert v.Z_CEIL + v.BTN_RECESS[2] >= top_of_button + 0.3
    assert v.TOP_T - v.BTN_RECESS[2] >= 0.8


def test_speaker_clamped_over_grille(vx):
    asm, parts = vx
    body, base = asm["plinth"], asm["base"]
    w, h, d = rs.SPK
    # cone down on its compressed gasket in the base's recess; body clamps its top at the front step and the bar
    assert v.Z_CONE == pytest.approx(v.SPK_FLOOR + v.SPK_FOAM)
    assert inside(base, (v.SPK_X, v.SPK_Y + h / 2 - 2, v.SPK_FLOOR - 0.2))
    assert not inside(base, (v.SPK_X - w / 2 - v.SPK_CLR + 0.1, v.SPK_Y, v.SPK_FLOOR + 0.2))
    assert inside(base, (v.SPK_X - w / 2 - v.SPK_CLR - 0.3, v.SPK_Y, v.SPK_FLOOR + 0.2))
    assert inside(body, (v.SPK_X, (v.CAV_Y0_SPK + v.CAV_Y0) / 2 + 0.5, v.Z_SPK_TOP + 0.2))            # front step
    bx0, bx1, by0, by1 = v.CLAMP_BAR
    assert inside(body, (v.SPK_X, (by0 + by1) / 2, v.Z_SPK_TOP + 0.2))                                 # bar
    assert not inside(body, (v.SPK_X, (by0 + by1) / 2, v.Z_SPK_TOP - 0.2))
    assert by0 >= v.BOARD_Y + rs.PCB_W / 2 + 1.0                                                       # off the board
    # the speaker's top clears the board's underside parts over it (caps <= 1.7) with its +0.5 tolerance
    assert v.Z_PCB_F - rs.CAP_H - (v.Z_SPK_TOP + rs.SPK_TOL) >= 0.15
    # grille: open holes under the cone, a decent open area, clear of the feet
    pts = v.grille_xy()
    area = len(pts) * math.pi * (v.GRILLE_HOLE / 2) ** 2
    assert len(pts) >= 60 and area >= 0.3 * math.pi * (rs.SPK_CONE_D / 2) ** 2
    for x, y in pts:
        assert not inside(base, (x, y, 0.8))
        assert math.hypot(x - v.SPK_X, y - v.SPK_Y) <= rs.SPK_CONE_D / 2
        for fx, fy in pl.feet():
            assert math.hypot(x - fx, y - fy) >= pl.FOOT_D / 2 + 1.0
    # fires down at the desk, through the gap the feet leave, away from the mics (which face up through the top)
    assert v.FEET_H >= 4.0


def test_xiao_flashable_from_outside(vx):
    asm, parts = vx
    body = asm["plinth"]
    x, y, z = v.xiao_usb_mouth()
    py, pz, _ = v.XIAO_PORT
    assert py >= 12.4 and pz >= 8.0                              # a typical USB-C overmold (12.4 x 6.5) passes
    assert pl.P_W / 2 - x <= 4.0                                  # the plug's 6.6 mm metal reaches the receptacle
    for k in range(12):
        px = x + 0.1 + k * (pl.P_W / 2 + 1 - x) / 11
        for dy, dz in ((0, 0), (5.5, 3.0), (-5.5, -3.0), (5.5, -3.0), (-5.5, 3.0)):
            assert not inside(body, (px, y + dy, z + dz)), (px, dy, dz)
    # the XIAO hangs beside the speaker, not over it
    xiao_x = sorted(v.at((xx, 0))[0] for xx in rs.XIAO_X)
    assert xiao_x[0] >= v.SPK_X + rs.SPK[0] / 2 + 1.0


def test_power_plug_room(vx):
    asm, parts = vx
    x, y, z = v.board_usb_mouth()
    ln, w, hgt = v.PLUG
    # a 15 mm plug plus >= 2 mm for its wires to turn before the left wall; wires reach the slack bay below
    assert x - ln - (-v.CAV_X) >= 2.0
    tx0, tx1 = pl.port_tun_x()
    assert tx0 - 2 <= x - ln / 2 <= tx1 + 8
    # the current budget from the rear socket (5 V / 3 A supply)
    assert sum(v.POWER_BUDGET_A.values()) <= 3.0 * 0.8


def test_base_screws_voice(vx):
    asm, parts = vx
    body, base = asm["plinth"], asm["base"]
    assert pl.BASE_SCREWS == v.BASE_SCREWS
    r = pl.BS_INSERT_D / 2 + pl.INSERT_WALL
    for x, y in v.BASE_SCREWS:
        for k in range(24):
            a = 2 * math.pi * k / 24
            for z in (pl.BASE_T + 0.3, pl.BASE_T + 3.0, pl.BASE_T + pl.BS_INSERT_L,
                      pl.BASE_T + pl.BS_INSERT_L + hw.TIP_RELIEF_L):
                assert inside(body, (x + r * math.cos(a), y + r * math.sin(a), z)), (x, y, k, z)
        assert not inside(base, (x + pl.BS_CBORE_D / 2 - 0.2, y, 1.0))
        assert not inside(body, (x, y, pl.BASE_T + 1.0))
        # clear of the speaker's recess and the feet
        dx = max(abs(x - v.SPK_X) - rs.SPK[0] / 2 - v.SPK_CLR, 0)
        dy = max(abs(y - v.SPK_Y) - rs.SPK[1] / 2 - v.SPK_CLR, 0)
        assert math.hypot(dx, dy) >= pl.BS_CBORE_D / 2 + 1.0, (x, y)
        for fx, fy in pl.feet():
            assert math.hypot(fx - x, fy - y) >= pl.FOOT_D / 2 + pl.BS_CBORE_D / 2 + 0.5
    # base inserts are in the open from below (nothing over them in the rebate): the driver goes straight in
    for x, y in v.BASE_SCREWS:
        for n, part in parts.items():
            assert vol(pl._zcyl(x, y, 6.0, -1, pl.BASE_T + 0.5), part) < 0.01, n


def test_underside_closed_voice(vx):
    asm, _ = vx
    body, base = asm["plinth"], asm["base"]
    z = 1.2                                                     # above the foot recesses, in the speaker floor
    grille = v.grille_xy()
    bad = []
    for i in range(35):
        x = -pl.P_W / 2 + 1.0 + i * (pl.P_W - 2.0) / 34
        for j in range(31):
            y = pl.P_D0 + 1.0 + j * (pl.P_D1 - pl.P_D0 - 2.0) / 30
            if any(math.hypot(x - sx, y - sy) < pl.BS_CBORE_D / 2 + 0.3 for sx, sy in pl.BASE_SCREWS):
                continue
            if any(math.hypot(x - gx, y - gy) < v.GRILLE_HOLE / 2 + 0.2 for gx, gy in grille):
                continue
            cx, cy = abs(x) - (pl.P_W / 2 - pl.P_R), min(y - pl.P_D0 - pl.P_R, pl.P_D1 - pl.P_R - y)
            if cx > 0 and cy < 0 and math.hypot(cx, cy) > pl.P_R - 1.0:
                continue
            if not (inside(body, (x, y, z)) or inside(base, (x, y, z))):
                bad.append((round(x, 1), round(y, 1)))
    x0, x1, y0, y1 = pl.rebate()
    bad = [p for p in bad if min(abs(p[0] - x0), abs(p[0] - x1), abs(p[1] - y0), abs(p[1] - y1)) > pl.BASE_CLR + 0.3
           and not any(abs(math.hypot(p[0] - lx, p[1] - ly) - pl.lug_r()) < pl.BASE_CLR + 0.3
                       for lx, ly in pl.lug_screws())]
    assert not bad, bad


def test_right_wall_closed_but_xiao_port(vx):
    asm, _ = vx
    body = asm["plinth"]
    _, yc, zc = v.xiao_usb_mouth()
    py, pz, _ = v.XIAO_PORT
    for k in range(25):
        y = pl.P_D0 + pl.P_R + k * (pl.P_D1 - pl.P_D0 - 2 * pl.P_R) / 24
        for z in [0.5 + 1.5 * i for i in range(int((v.P_H - 8.0) / 1.5) + 1)]:   # below the slab's notch
            if abs(y - yc) <= py / 2 + 0.1 and abs(z - zc) <= pz / 2 + 0.1:
                continue
            if abs(z - pl.BASE_T) < 0.6:
                continue
            assert inside(body, (pl.P_W / 2 - 0.4, y, z)) or inside(asm["base"], (pl.P_W / 2 - 0.4, y, z)), (y, z)


def test_print_orientation_voice():
    h0 = pl.P_H
    pp = v.print_parts()
    assert pl.P_H == h0                                                # print_parts leaves plinth.py as it was
    body, base = pp[v.PRINT_NAMES["plinth"]], pp[v.PRINT_NAMES["base"]]
    for part in (body, base):
        bb = part.val().BoundingBox()
        assert abs(bb.zmin) < 1e-6 and bb.xlen <= 220 and bb.ylen <= 220
    assert inside(body, (-40.0, -pl.P_D1 + 10.0, 0.3))                # top face on the bed
    assert inside(base, (-30.0, 0.0, 0.3))                            # base on its underside


def _tip_ratio(asm, extra):
    """Restoring moment over the moment of a push at the screen centre (per newton), no ballast. PETG parts at ~40 %
    effective density, the screen board 40 g, plus `extra` [(g, point)]."""
    items = []
    for n in ("bezel", "back", "plinth", "base"):
        val = asm[n].val()
        items.append((val.Volume() * 1.27 * 0.4 / 1000.0, val.Center()))
    items.append((40.0, pl.to_desk_pt((b.CX, b.CY, -2.0))))
    items += extra
    m = sum(i[0] for i in items)
    com = sum((i[1] * i[0] for i in items), cq.Vector(0, 0, 0)) / m
    tap_z = pl.to_desk_pt((b.CX, b.CY, s.Z_F)).z
    pivot = min(y for _, y in pl.feet() if y > 0) + pl.FOOT_D / 2
    xs = [x for x, _ in pl.feet()]
    assert min(xs) + 10 < com.x < max(xs) - 10, com
    return m / 1000.0 * 9.81 * (pivot - com.y) / tap_z


def test_tips_over_no_more_easily(vx):
    # Ryan's plain plinth stands fine with no ballast (2026-12-10). The voice one must resist a push at the screen at
    # least as well: it is 2.6 mm taller, but the ReSpeaker (15 g) and the speaker (40 g, a low guess; heavier only
    # helps) sit low and behind the slab.
    asm, _ = vx
    with v.plain():
        a0 = e.assembly()
        r_plain = _tip_ratio(a0, [])
    r_voice = _tip_ratio(asm, [(15.0, cq.Vector(v.BOARD_X, v.BOARD_Y, v.Z_PCB_F)),
                               (40.0, cq.Vector(v.SPK_X, v.SPK_Y, v.Z_CONE + rs.SPK[2] / 2))])
    assert r_voice >= r_plain, (r_voice, r_plain)


# the plain plinth's own checks, run on the voice body (they read plinth.py's globals, which voice() switches)
@pytest.mark.parametrize("check", [ta.test_tongue_fits_slot, ta.test_slab_sits_in_plinth, ta.test_screws_reach_inserts,
                                   ta.test_port_cable_path_clear, ta.test_sensor_window_light_tight,
                                   ta.test_sensor_lead_path_clear, ta.test_four_feet_in_base,
                                   tp.test_sensor_board_captured, tp.test_sensor_guides_clear_parts,
                                   tp.test_port_socket, tp.test_port_screws])
def test_plain_checks_on_voice(vx, check):
    asm, _ = vx
    check(asm)
