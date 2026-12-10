"""Voice plinth: the two-piece plinth (plinth.py) grown to hold a Seeed ReSpeaker Lite (XIAO ESP32-S3 on its back)
and Seeed's enclosed 4 ohm speaker, so the screen can be a Home Assistant voice satellite. Part dimensions and their
sources are in respeaker.py. Desk frame as in plinth.py (X right seen from the front, Y back, Z up).

Everything the plain plinth has stays: the tongue slot, the light-sensor pocket behind louvred front slots, the rear
USB-C socket, its tunnel and slack bay, the cable passage, the base on M3 button heads into 5 mm heat-set inserts.
The ballast pockets go (the plain plinth is stable without ballast, 2026-12-10).

Mics on the front face (Ryan, 2026-12-10): the board stands upright just behind the front face, long axis across,
mic side forward, so the mics face the bed instead of hiding under the backward-leaning screen.

Why 39.2 tall (was 30): the board is 34.0 tall standing up. Its bottom edge sits in a 0.8 groove in the base (floor
3.2 up), its top edge 0.6 into a groove in the top with 0.4 to spare, and 1.6 of top is left over the groove:
3.2 + 34.0 + 0.4 + 1.6 = 39.2.

Layout (seen from the front; drawn for the slab's channel on the left, SIDE = -1, as built):
- Board: mic face 2.2 behind a 2.0 front wall (Y -30.8), centre 9.5 right of centre and 20.2 up. XIAO end on the
  right: its USB-C faces a 8.5 x 13 opening in the right wall, so it can be flashed without opening anything. XMOS
  end (USB-C, jack, speaker connector) on the left.
- Mics: 71 apart at 20.2 up, each behind a 2.0 hole in the front face, sealed by a printed collar and a foam ring.
- RGB LED (and the small red LED): sealed like a mic, by a collar and a foam ring round both, so no light gets into
  the board room (or on to the sensor). No window by default (it would shine at the bed); LED_WINDOW = "skin" or
  "slot" opens one.
- Mute button: a 4.5 hole in the front face over it; the Usr button gets a recess.
- Light sensor: moved from the middle to the front-left corner, beside the board's XMOS end (the board takes the
  middle). Same pocket, guides, rim notch and louvres; the lead drops straight down the cable passage into it.
- Power: one rear USB-C. 5 V and GND are soldered to the XIAO's 5V and GND pads (they feed the ReSpeaker through the
  header) and run back through a channel to the rear socket. A USB-C pigtail into the ReSpeaker's own USB-C (the
  first design) no longer fits: the plug and its 15 mm would sit where the sensor now is.
- Speaker: as before: cone down in a recess in the base, firing at the desk through a grille, behind the slot. The
  body's underside clamps its back.
- Board mount: no screws. The PCB's long edges sit in grooves (top and base); two end blocks locate it across.
  Assembly: body upside down, board dropped into the top's groove, base on.
"""
import contextlib
import math

import cadquery as cq

import hardware as hw
import plinth as pl
import respeaker as rs

# --- heights ---
Z_BOARD0 = 3.2                        # PCB bottom edge: the floor of a 0.8 groove in the base (base top at 4.0)
BASE_GROOVE = pl.BASE_T - Z_BOARD0    # 0.8
TOP_CAPTURE = 0.6                     # PCB top edge into the top's groove
TOP_GROOVE_CLR = 0.4                  # PCB top edge -> groove roof
TOP_SKIN = 1.6                        # top over the groove
BZ = Z_BOARD0 + rs.PCB_W / 2          # 20.2: board centre height
Z_CEIL = Z_BOARD0 + rs.PCB_W - TOP_CAPTURE          # 36.6: the board room's ceiling
Z_GROOVE1 = Z_BOARD0 + rs.PCB_W + TOP_GROOVE_CLR    # 37.6
P_H = Z_GROOVE1 + TOP_SKIN                          # 39.2

# --- board, upright behind the front face ---
FRONT_T = 2.0                         # front wall in front of the board
Y_FRONT_IN = pl.P_D0 + FRONT_T        # -33.0
MIC_GAP = 2.2                         # front wall -> mic face: mic 1.28 + 0.32 to the collar as the board drops in
YM = Y_FRONT_IN + MIC_GAP             # -30.8: the board's mic-side face
Y_PCB_B = YM + rs.PCB_T               # -29.2: its XMOS-side face
BOARD_X = 9.5                         # board centre X (the XIAO end 0.5 short of the right wall's inside, 51.0)
GROOVE_CLR = 0.15                     # PCB in its grooves, front and back
END_CLR = 0.3                         # PCB end -> end block
# the board drops in through the base's rebate: the front rim (3.0) is notched behind a skin over its width, so the
# buttons (2.59 proud of the mic face) pass; a tab on the base fills the notch again, like the sensor's
RIM_SKIN = 1.5

# board room: in front of the slot, from the front wall to behind the XIAO
CAV_X = 51.5                          # side walls 2.5
BOARD_CAV = (-33.4, CAV_X, Y_FRONT_IN, -21.8)        # x0, x1, y0, y1 (z: base top -> Z_CEIL)

# --- speaker: cone down in the base's recess, behind the slot ---
SPK_FLOOR = 1.6                       # base floor under the speaker (the grille)
SPK_FOAM = 1.0                        # foam gasket on the speaker's face, compressed (1.5 mm foam)
Z_CONE = SPK_FLOOR + SPK_FOAM
Z_SPK_TOP = Z_CONE + rs.SPK[2]        # 24.6: the body's underside clamps here
SPK_X, SPK_Y = 3.15, 22.0             # speaker centre
SPK_CLR = 0.4                         # speaker in its base recess, each side
GRILLE_D, GRILLE_HOLE, GRILLE_PITCH = 34.0, 2.4, 3.4
FEET_H = 5.0                          # recommended foot height (the speaker fires into this gap)
CAV_Y1 = 55.5                         # back wall 2.5
CAV_Y0 = -1.0                         # behind the slot (2.4+ of wall to the slot's back face)
CAV_Y0_SPK = -3.3                     # below the speaker's top: room for the speaker's front face

# wire channels through the solid under the slot, from the board room to the speaker room (x0, x1, z0, z1)
PWR_CHAN = (31.5, 37.5, 7.0, 11.0)    # XIAO 5V / GND -> rear socket (clear of the right tongue screw's driver path)
SPK_CHAN = (-22.5, -16.5, 12.0, 20.0)  # speaker lead -> the board's speaker connector

# --- acoustic and light openings in the front face ---
MIC_HOLE_D = 2.0
COLLAR_OD, COLLAR_ID, COLLAR_H = 9.5, 6.0, 0.6   # foam ring (9.5 OD x 6 ID, 2 mm thick) between collar and PCB
FOAM_T = MIC_GAP - COLLAR_H                      # 1.6 compressed (20 %: the board slides over the rings)
# LEDs: a third collar and foam ring, like the mics', round both (they fit in 3.6 across); closed by default
LED_WINDOW = "none"                   # "none" (closed: no glow at the bed), "skin" (0.4 skin), "slot" (open)
LED_SLOT = (1.6, 4.4)                 # X, Z
MUTE_HOLE_D = 4.5                     # through the front face over the Mute button's cap (chamfered 0.8 outside)
BTN_RECESS = (5.6, 4.2, 0.7)          # over each button (4.6 x 3.2, 2.59 tall: 0.39 past the gap): X, Z, depth;
                                      # run down to the underside so the button passes as the board drops in

# XIAO USB-C opening in the right wall
XIAO_PORT = (8.5, 13.0, 1.5)          # Y, Z, corner radius (passes a USB-C plug's overmold, 6.5 x 12.4)
XIAO_SWEEP = 0.6                      # relief in the right wall's inside under the port: the receptacle's mouth
                                      # (0.16 past the wall's face) passes it as the board drops into its groove

# light sensor: the plain pocket, moved to the front-left corner (plinth.SENS_X), beside the board's XMOS end
SENS_X = -42.9                        # pocket -51.45 .. -34.35: 2.55 of side wall, 0.95 to the board room

# current from the rear socket (5 V), worst case at once. Estimates: the screen board's and the XU316's draw aren't
# published; the amp at 5 V into 4 ohm can't deliver more than about 3 W (5 V peak: 5^2 / (2 x 4)), so the speaker's
# 5 W rating is never reached: about 0.8 A at full volume (85 % efficient), less for speech.
POWER_BUDGET_A = {"screen board (ESP32-S3, 4.3 in backlight full)": 0.5, "ReSpeaker XU316 + codec": 0.2,
                  "XIAO ESP32-S3, Wi-Fi peaks": 0.35, "amplifier, full volume, 4 ohm": 0.8}

# base screws for the voice body (SIDE = -1 layout): the plain plinth's, with those in the speaker's and the board's
# way moved
BASE_SCREWS = [(48.2, -17.0), (48.2, 48.0), (-48.3, 2.0), (-48.3, 30.0), (-8.0, -14.0), (-23.0, 50.5), (27.0, 51.5)]
KEEP_R = hw.INSERT_HOLE_D / 2 + hw.INSERT_WALL + 0.5
KEEP_Z1 = pl.BASE_T + hw.INSERT_HOLE_L + hw.TIP_RELIEF_L + 1.0
PILLARS = [(27.0, 51.5)]              # inserts away from a wall: their boss runs up to the speaker room's ceiling
PORT_KEEP = (-47.0, -27.0, 44.0, 14.5)          # x0, x1, y0, z1: solid round the rear socket's pocket and pilots


_PLAIN = (pl.P_H, pl.BALLAST, list(pl.BASE_SCREWS), pl.SENS_X)


def _set(h, ballast, screws, sens_x):
    pl.set_height(h)
    pl.BALLAST, pl.BASE_SCREWS = ballast, list(screws)
    pl.SENS_X = sens_x
    pl.SENS_WIN_X = sens_x + pl.SENS_ELEM_DX


def _saved():
    return (pl.P_H, pl.BALLAST, pl.BASE_SCREWS, pl.SENS_X)


@contextlib.contextmanager
def plain():
    """The plain plinth's settings, even inside voice() (restored on exit)."""
    saved = _saved()
    _set(*_PLAIN)
    try:
        yield
    finally:
        _set(*saved)


@contextlib.contextmanager
def voice():
    """Switch plinth.py to the voice body: its height, no ballast, its base screws, the sensor in the corner."""
    assert pl.SIDE == -1, "the voice layout is drawn for the slab's channel on the left"
    assert pl.REAR_EXIT == "port", "the voice plinth needs the rear USB-C socket"
    saved = _saved()
    _set(P_H, False, BASE_SCREWS, SENS_X)
    try:
        yield
    finally:
        _set(*saved)


_box, _zcyl = pl._box, pl._zcyl


def _ycyl(x, z, d, y0, y1):
    return cq.Workplane("XZ").workplane(offset=-y0).center(x, z).circle(d / 2).extrude(-(y1 - y0))


def to_desk(wp):
    """Board (rel) frame -> desk: mic side forward, rel x to desk -X (XIAO end right), rel y up, mic face at YM."""
    return (wp.rotate((0, 0, 0), (1, 0, 0), 90).rotate((0, 0, 0), (0, 0, 1), 180)
            .translate((BOARD_X, YM, BZ)))


def at(rel_xy):
    """A board-frame (x, y) as desk (X, Z) on the board's face."""
    return (BOARD_X - rel_xy[0], BZ + rel_xy[1])


def pcb_x():
    return (BOARD_X - rs.PCB_L / 2, BOARD_X + rs.PCB_L / 2)


def mic_xz():
    return [at(m) for m in rs.MICS]


def collar_xz():
    """Every collar + foam ring: the two mics and the LEDs."""
    return mic_xz() + [led_xz()]


def led_xz():
    """Centre of the two LEDs, desk X, Z."""
    return at(((rs.LED_RGB[0] + rs.LED_RED[0]) / 2, (rs.LED_RGB[1] + rs.LED_RED[1]) / 2))


def xiao_usb_mouth():
    """(x, y, z) of the XIAO's USB-C mouth centre."""
    x, z = at((rs.XIAO_X[0] - rs.XIAO_USB_OUT, 0.0))
    return x, Y_PCB_B + rs.xiao_usb_z(), z


def spk_conn_xyz():
    """Top of the board's speaker connector (its plug goes in from behind), desk."""
    (x0, x1), (y0, y1), h = rs.SPK_CONN
    x, z = at(((x0 + x1) / 2, (y0 + y1) / 2))
    return x, Y_PCB_B + h, z


def spk_box(clr=0.0, z0=None, z1=None):
    w, h, d = rs.SPK
    return _box(SPK_X - w / 2 - clr, SPK_X + w / 2 + clr, SPK_Y - h / 2 - clr, SPK_Y + h / 2 + clr,
                Z_CONE if z0 is None else z0, Z_SPK_TOP if z1 is None else z1)


def ear_pocket():
    """Room for the speaker's front ear (it reaches under the slot's back wall)."""
    tip = SPK_Y - rs.SPK_EAR_SPAN / 2
    return _box(SPK_X - rs.SPK_EAR_W / 2 - 1.0, SPK_X + rs.SPK_EAR_W / 2 + 1.0, tip - 0.8, CAV_Y0_SPK + 0.01,
                pl.Z_CAV, Z_CONE + rs.SPK_EAR_Z[1] + 1.0)


def chan_box(ch):
    x0, x1, z0, z1 = ch
    return _box(x0, x1, BOARD_CAV[3] - 0.5, CAV_Y0 + 0.5, z0, z1)


def cavity():
    """The board room at the front, the speaker room behind the slot, the wire channels between, less the plastic
    kept round the base inserts and the rear socket."""
    bx0, bx1, by0, by1 = BOARD_CAV
    c = _box(bx0, bx1, by0, by1, pl.Z_CAV, Z_CEIL)
    c = c.union(_box(-CAV_X, CAV_X, CAV_Y0, CAV_Y1, pl.Z_CAV, Z_SPK_TOP))
    c = c.union(spk_box(0.5, pl.Z_CAV, Z_SPK_TOP).intersect(_box(-CAV_X, CAV_X, CAV_Y0_SPK, CAV_Y1, -1, 99)))
    c = c.union(ear_pocket())
    for ch in (PWR_CHAN, SPK_CHAN):
        c = c.union(chan_box(ch))
    for x, y in BASE_SCREWS:
        c = c.cut(_zcyl(x, y, 2 * KEEP_R, pl.Z_CAV - 1, Z_SPK_TOP + 1 if (x, y) in PILLARS else KEEP_Z1))
    x0, x1, y0, z1 = PORT_KEEP
    return c.cut(_box(x0, x1, y0, pl.P_D1, pl.Z_CAV - 1, z1))


def end_blocks():
    """Blocks beyond each end of the PCB, from the front wall to just short of its back face: they locate it across.
    At the XIAO end they leave the XIAO's USB-C free."""
    x0, x1 = pcb_x()
    y0, y1 = Y_FRONT_IN - 0.01, Y_PCB_B - 0.1
    left = _box(x0 - END_CLR - 0.8, x0 - END_CLR, y0, y1, pl.BASE_T, Z_CEIL + 0.01)
    _, _, zc = xiao_usb_mouth()
    hz = XIAO_PORT[1] / 2
    right = _box(x1 + END_CLR, CAV_X + 0.1, y0, y1, pl.BASE_T, zc - hz).union(
        _box(x1 + END_CLR, CAV_X + 0.1, y0, y1, zc + hz, Z_CEIL + 0.01))
    return left.union(right)


def rim_notches():
    """Notches in the rim (x0, x1, y0, y1) the board's parts drop through: across its front for the buttons and mics,
    and at the right for the XIAO's USB-C mouth. The base fills each with a tab, flush with the underside."""
    x0, x1 = pcb_x()
    r = pl.rebate()
    _, yc, _ = xiao_usb_mouth()
    hw_ = rs.XIAO_USB[1] / 2 + 0.4
    return [(x0 - END_CLR, x1 + END_CLR, pl.P_D0 + RIM_SKIN, r[2] + 1.0),
            (r[1] - 1.0, CAV_X + XIAO_SWEEP, yc - hw_, yc + hw_)]


def body():
    """Voice plinth body (call inside voice())."""
    p = pl.body().cut(cavity())
    for nx0, nx1, ny0, ny1 in rim_notches():
        p = p.cut(_box(nx0, nx1, ny0, ny1, -1, pl.BASE_T))
    # the top's groove for the PCB's top edge
    x0, x1 = pcb_x()
    p = p.cut(_box(x0 - END_CLR, x1 + END_CLR, YM - GROOVE_CLR, Y_PCB_B + GROOVE_CLR, Z_CEIL - 0.01, Z_GROOVE1))
    # on the front wall's inside: mic collars, the LED's light collar, the end blocks
    for x, z in collar_xz():
        p = p.union(_ycyl(x, z, COLLAR_OD, Y_FRONT_IN - 0.01, Y_FRONT_IN + COLLAR_H).cut(
            _ycyl(x, z, COLLAR_ID, Y_FRONT_IN - 1, Y_FRONT_IN + COLLAR_H + 1)))
    p = p.union(end_blocks())
    # through the front face: mic holes, the LED window, the mute button; recesses over the buttons
    for x, z in mic_xz():
        p = p.cut(_ycyl(x, z, MIC_HOLE_D, pl.P_D0 - 1, Y_FRONT_IN + 1))
    x, z = led_xz()
    sw, sh = LED_SLOT
    if LED_WINDOW == "slot":
        p = p.cut(_box(x - sw / 2, x + sw / 2, pl.P_D0 - 1, Y_FRONT_IN + 1, z - sh / 2, z + sh / 2))
    elif LED_WINDOW == "skin":
        p = p.cut(_box(x - sw / 2, x + sw / 2, pl.P_D0 + 0.4, Y_FRONT_IN + 1, z - sh / 2, z + sh / 2))
    else:
        assert LED_WINDOW == "none", LED_WINDOW
    bw, bh, bd = BTN_RECESS
    for bx, bz in (at(rs.BTN_MUTE), at(rs.BTN_USR)):
        p = p.cut(_box(bx - bw / 2, bx + bw / 2, Y_FRONT_IN - bd, Y_FRONT_IN + 1, pl.Z_CAV, bz + bh / 2))
    mx, mz = at(rs.BTN_MUTE)
    p = p.cut(_ycyl(mx, mz, MUTE_HOLE_D, pl.P_D0 - 1, Y_FRONT_IN + 1))
    p = p.cut(cq.Workplane("XZ").workplane(offset=-(pl.P_D0 + 0.8)).center(mx, mz).circle(MUTE_HOLE_D / 2)
              .workplane(offset=0.8).circle(MUTE_HOLE_D / 2 + 0.8).loft())
    # the XIAO's USB-C, through the right wall, and the relief its mouth drops past
    _, yc, zc = xiao_usb_mouth()
    py, pz, pr = XIAO_PORT
    hole = (cq.Workplane("YZ").workplane(offset=CAV_X - 1).center(yc, zc).rect(py, pz).extrude(pl.P_W / 2 - CAV_X + 3)
            .edges("|X").fillet(pr))
    p = p.cut(hole)
    uw = rs.XIAO_USB[1]
    p = p.cut(_box(CAV_X - 0.1, CAV_X + XIAO_SWEEP, yc - uw / 2 - 0.4, yc + uw / 2 + 0.4, pl.Z_CAV, zc))
    return p


def grille_xy():
    pts = []
    r = GRILLE_D / 2 - GRILLE_HOLE / 2
    n = int(r / GRILLE_PITCH) + 1
    for j in range(-2 * n, 2 * n + 1):
        y = j * GRILLE_PITCH * math.sqrt(3) / 2
        for i in range(-n - 1, n + 2):
            x = (i + (j % 2) / 2) * GRILLE_PITCH
            if math.hypot(x, y) <= r:
                pts.append((SPK_X + x, SPK_Y + y))
    return pts


def base():
    """Voice plinth base (call inside voice())."""
    b = pl.base()
    # the speaker's recess (its foam gasket and the bottom of its body), with the grille in its floor
    b = b.cut(spk_box(SPK_CLR, SPK_FLOOR, pl.BASE_T + 1))
    g = None
    for x, y in grille_xy():
        h = _zcyl(x, y, GRILLE_HOLE, -1, SPK_FLOOR + 0.5)
        g = h if g is None else g.union(h)
    b = b.cut(g)
    # tabs that fill the rim's notches the board drops through, flush with the underside
    c = pl.BASE_CLR
    (fx0, fx1, fy0, _), (rx0, rx1, ry0, ry1) = rim_notches()
    r = pl.rebate()
    b = b.union(_box(fx0 + c, fx1 - c, fy0 + c, r[2] + c + 0.5, 0, pl.BASE_T))
    b = b.union(_box(r[1] - c - 0.5, rx1 - c, ry0 + c, ry1 - c, 0, pl.BASE_T))
    # the groove for the PCB's bottom edge
    x0, x1 = pcb_x()
    return b.cut(_box(x0 - END_CLR, x1 + END_CLR, YM - GROOVE_CLR, Y_PCB_B + GROOVE_CLR, Z_BOARD0, pl.BASE_T + 1))


def build():
    with voice():
        return {"plinth": body(), "base": base()}


# --- stand-ins (desk frame) for checks and renders ---
def board():
    """The ReSpeaker Lite and XIAO in place, one solid per part."""
    return {k: to_desk(v) for k, v in rs.board_parts().items()}


def speaker():
    return {k: v.translate((SPK_X, SPK_Y, Z_CONE)) for k, v in rs.speaker_parts().items()}


def foam():
    """Mic foam rings and the speaker's gasket (compressed thickness)."""
    rings = None
    for x, z in collar_xz():
        r = _ycyl(x, z, COLLAR_OD, Y_FRONT_IN + COLLAR_H, YM).cut(_ycyl(x, z, COLLAR_ID, Y_FRONT_IN, YM + 1))
        rings = r if rings is None else rings.union(r)
    w, h, _ = rs.SPK
    gasket = _box(SPK_X - w / 2, SPK_X + w / 2, SPK_Y - h / 2, SPK_Y + h / 2, SPK_FLOOR, Z_CONE).cut(
        _zcyl(SPK_X, SPK_Y, rs.SPK_CONE_D + 1.0, 0, 10))
    return {"foam_mic": rings, "foam_spk": gasket}


def wires():
    """Power pair (XIAO 5V/GND -> rear socket) and the speaker lead, as 3 mm bundles along their channels: from the
    board room through the solid under the slot into the speaker room."""
    out = {}
    for n, (x0, x1, z0, z1), y1 in (("wire_pwr", PWR_CHAN, CAV_Y0 + 3.0), ("wire_spk", SPK_CHAN, CAV_Y0_SPK - 0.3)):
        xc, zc = (x0 + x1) / 2, (z0 + z1) / 2
        out[n] = _box(xc - 1.5, xc + 1.5, BOARD_CAV[3] - 1.0, y1, zc - 1.5, zc + 1.5)
    return out


# --- export ---
PRINT_NAMES = {"plinth": "nightstand_voice_plinth", "base": "nightstand_voice_plinth_base"}


def print_parts():
    """Body upside down (top on the bed, every cavity opens upward), base on its underside, as plinth.py's."""
    pp = build()
    pt = pp["plinth"].rotate((0, 0, 0), (1, 0, 0), 180)
    pt = pt.translate((0, 0, -pt.val().BoundingBox().zmin))
    return {PRINT_NAMES["plinth"]: pt, PRINT_NAMES["base"]: pp["base"]}


def standins():
    """Every non-printed part in place (desk frame), for renders: boards, speaker, foam, wires, inserts, screws."""
    import hardware as hw_
    with voice():
        out = {f"board_{k}": v for k, v in board().items()}
        out.update({f"spk_{k}": v for k, v in speaker().items()})
        out.update(foam())
        out.update(wires())
        out["sensor"] = pl.sensor_board_box()
        out["port"] = pl.port_box()
        ins = None
        for x, y in BASE_SCREWS:
            i_ = _zcyl(x, y, hw_.INSERT_OD, pl.BASE_T, pl.BASE_T + hw_.INSERT_LEN)
            ins = i_ if ins is None else ins.union(i_)
        out["inserts"] = ins
        bs = None
        for x, y in BASE_SCREWS:
            s_ = _zcyl(x, y, hw_.BH_HEAD_D, pl.BS_CBORE_H - hw_.BH_HEAD_H, pl.BS_CBORE_H).union(
                _zcyl(x, y, 3.0, pl.BS_CBORE_H, pl.BS_CBORE_H + pl.BS_L))
            bs = s_ if bs is None else bs.union(s_)
        out["base_screws"] = bs
    return out


def export(out_dir="out/voice", with_standins=True):
    import os
    import shutil
    if os.path.isdir(os.path.join(out_dir, "standins")):
        shutil.rmtree(os.path.join(out_dir, "standins"))
    os.makedirs(out_dir, exist_ok=True)
    for name, part in print_parts().items():
        cq.exporters.export(part, os.path.join(out_dir, name + ".stl"), tolerance=0.05, angularTolerance=0.1)
    if with_standins:
        sd = os.path.join(out_dir, "standins")
        os.makedirs(sd, exist_ok=True)
        with voice():
            asm = slab_desk()
        for name, part in {**asm, **standins()}.items():
            cq.exporters.export(part, os.path.join(sd, name + ".stl"), tolerance=0.05, angularTolerance=0.1)


def slab_desk():
    """The slab's bezel and back cover in place on the voice plinth (desk frame); call inside voice()."""
    import slab as s
    sl = s.build()
    return {"bezel": pl.to_desk(sl["bezel"]), "back": pl.to_desk(sl["back"])}
