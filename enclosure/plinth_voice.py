"""Voice plinth: the two-piece plinth (plinth.py) grown to hold a Seeed ReSpeaker Lite (XIAO ESP32-S3 on its back)
and Seeed's enclosed 4 ohm speaker, so the screen can be a Home Assistant voice satellite. Part dimensions and their
sources are in respeaker.py. Desk frame as in plinth.py (X right seen from the front, Y back, Z up).

Everything the plain plinth has stays as it is: the tongue slot, the light-sensor pocket behind the louvred front
slots, the rear USB-C socket, its tunnel and slack bay, the cable passage, the base on M3 button heads into 5 mm
heat-set inserts. The ballast pockets go (the plain plinth is stable without ballast, 2026-12-10).

Why 2.6 mm taller (P_H 32.6, was 30): the speaker is 22 deep and its radiating face is 44.6 x 49.6, so it can only lie
flat. The footprint (102 x 87 inside) can't hold the 82 x 34 board and the 44.6 x 49.6 speaker side by side, so the
speaker sits under the board's middle, where the board's underside has nothing taller than 1.7 mm (1206 caps); the
XIAO and the connectors at its two ends hang down beside the speaker. Stack: base floor 1.6 + foam 1.0 + speaker 22.0
+ 0.7 + caps 1.7 + PCB 1.6 + mic gap 2.0 + top 2.0 = 32.6. Firing the speaker out the back or a side would need it on
edge: a 50+ mm plinth.

Layout (seen from the front; the layout is for the slab's channel on the left, SIDE = -1, as built):
- Board: mic side up, 2.0 under the top, behind the slab (centre 8 right of centre, 18 back), long axis across.
  XIAO end on the right: its USB-C faces a 13 x 8.5 opening in the right wall, so it can be flashed without opening
  anything. XMOS end on the left, over the slack bay: a short USB-C pigtail in its USB-C takes 5 V from the rear socket.
- Mics: 71 apart, each under a 2.0 hole in the top. A printed collar round each hole and a foam ring between it and the
  PCB seal the mic to its hole, so it hears the room, not the cavity.
- RGB LED (and the small red LED next to it): a printed light collar from the top down to 0.2 above the PCB, round
  both, over a slot in the top. The LED's light only gets out through the slot, behind the screen: nothing reaches the
  light sensor, which looks out the front through its own walled pocket.
- Mute button: a 4.5 mm hole over it in the top (press with a fingernail or a pen); the Usr button gets a recess.
- Speaker: cone down, in a recess in the base, on a foam gasket over a round grille in the base: it fires at the desk
  under the plinth (away from the mics, which face up), and the sound comes out round the plinth's edge through the
  gap the feet leave. Use 4-6 mm tall feet. The body clamps its top (a step at the front, a bar at the back).
- Board mount: two M2 x 4 self-tapping screws from below through the XIAO end's holes into standoffs on the top's
  underside; at the XMOS end two pins on the standoffs locate the holes and a post on the base holds the board up (the
  XMOS end's holes are crowded by the USB-C and the jack on the screw-head side).
"""
import contextlib
import math

import cadquery as cq

import hardware as hw
import plinth as pl
import respeaker as rs

P_H = 32.6
TOP_T = 2.0
Z_CEIL = P_H - TOP_T                  # underside of the top
MIC_GAP = 2.0                         # board's mic-side face -> underside of the top (mic 1.28 + foam ring)
Z_MIC_FACE = Z_CEIL - MIC_GAP         # 28.6
Z_PCB_F = Z_MIC_FACE - rs.PCB_T       # 27.0: the XMOS-side face
BOARD_X, BOARD_Y = 8.0, 18.0          # where the board's centre goes (desk X, Y)

# speaker: cone down in the base's recess
SPK_FLOOR = 1.6                       # base floor under the speaker (the grille)
SPK_FOAM = 1.0                        # foam gasket on the speaker's face, compressed (1.5 mm foam)
Z_CONE = SPK_FLOOR + SPK_FOAM
Z_SPK_TOP = Z_CONE + rs.SPK[2]        # 24.6: the body clamps here
SPK_X, SPK_Y = 3.15, 22.0             # speaker centre: between the XIAO (2.5 off) and the jack (0.85 off)
SPK_CLR = 0.4                         # speaker in its base recess, each side
GRILLE_D, GRILLE_HOLE, GRILLE_PITCH = 34.0, 2.4, 3.4
FEET_H = 5.0                          # recommended foot height (the speaker fires into this gap)

# cavity inside the body
CAV_X = 51.5                          # side walls 2.5
CAV_Y1 = 55.5                         # back wall 2.5
CAV_Y0 = -1.0                         # behind the slot (2.4+ of wall to the slot's back face)
CAV_Y0_SPK = -3.3                     # below the speaker's top: room for the speaker's front face
CLAMP_BAR = (-15.0, 15.0, 38.0, 44.0)  # x (about SPK_X), y: bar on the speaker's top, behind the board

# board mount
STANDOFF_D = 4.6                      # on the mic side round each hole (K1 is 2.8 from the front XIAO-end hole)
BOARD_SCREW = (2.0, 4.0)              # M2 x 4 self-tapping pan head, from below
PILOT_D, PILOT_L = 1.6, 3.0           # into the standoff and the top: 1.0 of top left over it
PIN_D, PIN_L = 2.0, 1.2               # locating pins in the XMOS end's holes (shorter than the PCB)
POST_TIP_D, POST_FOOT_D = 3.0, 6.0    # base post under the XMOS end

# acoustic and light openings in the top
MIC_HOLE_D = 2.0
COLLAR_OD, COLLAR_ID, COLLAR_H = 9.5, 6.0, 0.8   # foam ring (9.5 OD x 6 ID, 2 mm thick) between collar and PCB
FOAM_T = MIC_GAP - COLLAR_H                      # 1.2 compressed
LED_WINDOW = "slot"                   # "slot" (open), "skin" (0.4 skin: glows through light filament), "none"
LED_SLOT = (1.6, 4.4)                 # X, Y
LED_COLLAR_IN = (3.4, 5.4)            # inside of the light collar (round both LEDs), X, Y
LED_COLLAR_WALL = 1.0
LED_COLLAR_GAP = 0.2                  # collar end -> PCB
MUTE_HOLE_D = 4.5                     # through the top over the Mute button's cap (chamfered 0.8 outside)
BTN_RECESS = (5.6, 4.2, 1.0)          # over each button (4.6 x 3.2, 2.59 tall: 0.59 above the gap): X, Y, depth

# XIAO USB-C opening in the right wall
XIAO_PORT = (13.0, 8.5, 1.5)          # Y, Z, corner radius (passes a USB-C plug's overmold)

# power pigtail into the board's own USB-C: a USB-C plug with 2 wires (5V, GND), overmold up to this envelope
PLUG = (15.0, 12.4, 6.4)              # length past the mouth, width, height

# current from the rear socket (5 V), worst case at once. Estimates: the screen board's and the XU316's draw aren't
# published; the amp at 5 V into 4 ohm can't deliver more than about 3 W (5 V peak: 5^2 / (2 x 4)), so the speaker's
# 5 W rating is never reached: about 0.8 A at full volume (85 % efficient), less for speech.
POWER_BUDGET_A = {"screen board (ESP32-S3, 4.3 in backlight full)": 0.5, "ReSpeaker XU316 + codec": 0.2,
                  "XIAO ESP32-S3, Wi-Fi peaks": 0.35, "amplifier, full volume, 4 ohm": 0.8}

# base screws for the voice body (SIDE = -1 layout): the plain plinth's, with the two that land in the speaker moved
BASE_SCREWS = [(48.2, -27.0), (48.2, 48.0), (-48.3, 2.0), (-48.3, 30.0), (-8.0, -14.0), (-23.0, 50.5), (27.0, 51.5)]
KEEP_R = hw.INSERT_HOLE_D / 2 + hw.INSERT_WALL + 0.5
KEEP_Z1 = pl.BASE_T + hw.INSERT_HOLE_L + hw.TIP_RELIEF_L + 1.0
PILLARS = [(27.0, 51.5)]              # inserts away from a wall: their boss runs up to the top
PORT_KEEP = (-47.0, -27.0, 44.0, 14.5)          # x0, x1, y0, z1: solid round the rear socket's pocket and pilots


_PLAIN = (pl.P_H, pl.BALLAST, list(pl.BASE_SCREWS))


@contextlib.contextmanager
def plain():
    """The plain plinth's settings, even inside voice() (restored on exit)."""
    saved = (pl.P_H, pl.BALLAST, pl.BASE_SCREWS)
    pl.set_height(_PLAIN[0])
    pl.BALLAST, pl.BASE_SCREWS = _PLAIN[1], list(_PLAIN[2])
    try:
        yield
    finally:
        pl.set_height(saved[0])
        pl.BALLAST, pl.BASE_SCREWS = saved[1], saved[2]


@contextlib.contextmanager
def voice():
    """Switch plinth.py to the voice body's height, no ballast and its base screws (restored on exit)."""
    assert pl.SIDE == -1, "the voice layout is drawn for the slab's channel on the left"
    assert pl.REAR_EXIT == "port", "the voice plinth needs the rear USB-C socket"
    saved = (pl.P_H, pl.BALLAST, pl.BASE_SCREWS)
    pl.set_height(P_H)
    pl.BALLAST = False
    pl.BASE_SCREWS = list(BASE_SCREWS)
    try:
        yield
    finally:
        pl.set_height(saved[0])
        pl.BALLAST, pl.BASE_SCREWS = saved[1], saved[2]


_box, _zcyl = pl._box, pl._zcyl


def to_desk(wp):
    """Board (rel) frame -> desk: turned over (180 about Y), centre at BOARD_X / BOARD_Y, mic face at Z_MIC_FACE."""
    return wp.rotate((0, 0, 0), (0, 1, 0), 180).translate((BOARD_X, BOARD_Y, Z_MIC_FACE))


def at(rel_xy):
    """A board-frame (x, y) in desk X, Y."""
    return (BOARD_X - rel_xy[0], BOARD_Y + rel_xy[1])


def mic_xy():
    return [at(m) for m in rs.MICS]


def led_xy():
    """Centre of the two LEDs, desk."""
    return at(((rs.LED_RGB[0] + rs.LED_RED[0]) / 2, (rs.LED_RGB[1] + rs.LED_RED[1]) / 2))


def screw_holes():
    """Board holes at the XIAO end (screwed) and at the XMOS end (pinned), desk X, Y."""
    xiao = [at(h) for h in rs.HOLES if h[0] < 0]
    xmos = [at(h) for h in rs.HOLES if h[0] > 0]
    return xiao, xmos


def post_xy():
    return at(rs.POST_SPOT)


def xiao_usb_mouth():
    """(x, y, z) of the XIAO's USB-C mouth centre."""
    x, y = at((rs.XIAO_X[0] - rs.XIAO_USB_OUT, 0.0))
    return x, y, Z_PCB_F - rs.xiao_usb_z()


def board_usb_mouth():
    (x0, x1), (y0, y1), h = rs.USB_C
    x, y = at((x1, (y0 + y1) / 2))
    return x, y, Z_PCB_F - h / 2


def spk_box(clr=0.0, z0=None, z1=None):
    w, h, d = rs.SPK
    return _box(SPK_X - w / 2 - clr, SPK_X + w / 2 + clr, SPK_Y - h / 2 - clr, SPK_Y + h / 2 + clr,
                Z_CONE if z0 is None else z0, Z_SPK_TOP if z1 is None else z1)


def ear_pocket():
    """Room for the speaker's front ear (it reaches under the slot's back wall)."""
    tip = SPK_Y - rs.SPK_EAR_SPAN / 2
    return _box(SPK_X - rs.SPK_EAR_W / 2 - 1.0, SPK_X + rs.SPK_EAR_W / 2 + 1.0, tip - 0.8, CAV_Y0_SPK + 0.01,
                pl.Z_CAV, Z_CONE + rs.SPK_EAR_Z[1] + 1.0)


def cavity():
    """The voice cavity: the board's room under the top, and the speaker's under it, less the plastic kept round the
    base inserts and the rear socket."""
    c = _box(-CAV_X, CAV_X, CAV_Y0, CAV_Y1, pl.Z_CAV, Z_CEIL)
    c = c.union(spk_box(0.5, pl.Z_CAV, Z_SPK_TOP).intersect(_box(-CAV_X, CAV_X, CAV_Y0_SPK, CAV_Y1, -1, 99)))
    c = c.union(_box(SPK_X - rs.SPK[0] / 2 - 0.5, SPK_X + rs.SPK[0] / 2 + 0.5, CAV_Y0_SPK, CAV_Y0 + 0.01,
                     pl.Z_CAV, Z_SPK_TOP))
    c = c.union(ear_pocket())
    for x, y in BASE_SCREWS:
        c = c.cut(_zcyl(x, y, 2 * KEEP_R, pl.Z_CAV - 1, Z_CEIL + 1 if (x, y) in PILLARS else KEEP_Z1))
    x0, x1, y0, z1 = PORT_KEEP
    return c.cut(_box(x0, x1, y0, pl.P_D1, pl.Z_CAV - 1, z1))


def light_collar(gap=LED_COLLAR_GAP):
    x, y = led_xy()
    iw, il = LED_COLLAR_IN
    t = LED_COLLAR_WALL
    outer = _box(x - iw / 2 - t, x + iw / 2 + t, y - il / 2 - t, y + il / 2 + t, Z_MIC_FACE + gap, Z_CEIL + 0.01)
    return outer.cut(_box(x - iw / 2, x + iw / 2, y - il / 2, y + il / 2, Z_MIC_FACE - 1, Z_CEIL + 1))


def body():
    """Voice plinth body (call inside voice())."""
    p = pl.body().cut(cavity())
    # on the top's underside: standoffs (screwed at the XIAO end, pinned at the XMOS end), mic collars, the LED's light
    # collar, the bar that clamps the speaker
    xiao, xmos = screw_holes()
    for x, y in xiao + xmos:
        p = p.union(_zcyl(x, y, STANDOFF_D, Z_MIC_FACE, Z_CEIL + 0.01))
    for x, y in xmos:
        p = p.union(_zcyl(x, y, PIN_D, Z_MIC_FACE - PIN_L, Z_MIC_FACE + 0.01))
    for x, y in mic_xy():
        p = p.union(_zcyl(x, y, COLLAR_OD, Z_CEIL - COLLAR_H, Z_CEIL + 0.01).cut(
            _zcyl(x, y, COLLAR_ID, Z_CEIL - COLLAR_H - 1, Z_CEIL + 0.02)))
    p = p.union(light_collar())
    bx0, bx1, by0, by1 = CLAMP_BAR
    p = p.union(_box(SPK_X + bx0, SPK_X + bx1, by0, by1, Z_SPK_TOP, Z_CEIL + 0.01))
    # through the top: mic holes, the LED window, the mute button; recess over the Usr button; M2 pilots
    for x, y in mic_xy():
        p = p.cut(_zcyl(x, y, MIC_HOLE_D, Z_CEIL - 1, P_H + 1))
    x, y = led_xy()
    sw, sl = LED_SLOT
    if LED_WINDOW == "slot":
        p = p.cut(_box(x - sw / 2, x + sw / 2, y - sl / 2, y + sl / 2, Z_CEIL - 1, P_H + 1))
    elif LED_WINDOW == "skin":
        p = p.cut(_box(x - sw / 2, x + sw / 2, y - sl / 2, y + sl / 2, Z_CEIL - 1, P_H - 0.4))
    bw, bl, bd = BTN_RECESS
    for bx, by in (at(rs.BTN_MUTE), at(rs.BTN_USR)):
        p = p.cut(_box(bx - bw / 2, bx + bw / 2, by - bl / 2, by + bl / 2, Z_CEIL - 1, Z_CEIL + bd))
    mx, my = at(rs.BTN_MUTE)
    p = p.cut(_zcyl(mx, my, MUTE_HOLE_D, Z_CEIL - 1, P_H + 1))
    p = p.cut(cq.Workplane("XY").workplane(offset=P_H - 0.8).center(mx, my).circle(MUTE_HOLE_D / 2)
              .workplane(offset=0.8).circle(MUTE_HOLE_D / 2 + 0.8).loft())
    for x, y in xiao:
        p = p.cut(_zcyl(x, y, PILOT_D, Z_MIC_FACE - 1, Z_MIC_FACE + PILOT_L))
    # the XIAO's USB-C, through the right wall
    _, yc, zc = xiao_usb_mouth()
    py, pz, pr = XIAO_PORT
    hole = (cq.Workplane("YZ").workplane(offset=CAV_X - 1).center(yc, zc).rect(py, pz).extrude(pl.P_W / 2 - CAV_X + 3)
            .edges("|X").fillet(pr))
    return p.cut(hole)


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
    # post under the XMOS end of the board (a cone: stiff foot, small tip on a bare spot of the PCB)
    x, y = post_xy()
    b = b.union(cq.Workplane("XY").workplane(offset=pl.BASE_T - 0.01).center(x, y).circle(POST_FOOT_D / 2)
                .workplane(offset=Z_PCB_F - pl.BASE_T + 0.01).circle(POST_TIP_D / 2).loft())
    return b


def build():
    with voice():
        return {"plinth": body(), "base": base()}


# --- stand-ins (desk frame) for checks and renders ---
def board():
    """The ReSpeaker Lite and XIAO in place, one solid per part."""
    return {k: to_desk(v) for k, v in rs.board_parts().items()}


def speaker():
    return {k: v.translate((SPK_X, SPK_Y, Z_CONE)) for k, v in rs.speaker_parts().items()}


def plug():
    """The power pigtail's USB-C plug in the board's USB-C, and its two wires' first bend."""
    x, y, z = board_usb_mouth()
    ln, w, h = PLUG
    return _box(x - ln, x + 0.01, y - w / 2, y + w / 2, z - h / 2, z + h / 2)


def foam():
    """Mic foam rings and the speaker's gasket (compressed thickness)."""
    rings = None
    for x, y in mic_xy():
        r = _zcyl(x, y, COLLAR_OD, Z_MIC_FACE, Z_CEIL - COLLAR_H).cut(_zcyl(x, y, COLLAR_ID, Z_MIC_FACE - 1, Z_CEIL))
        rings = r if rings is None else rings.union(r)
    w, h, _ = rs.SPK
    gasket = _box(SPK_X - w / 2, SPK_X + w / 2, SPK_Y - h / 2, SPK_Y + h / 2, SPK_FLOOR, Z_CONE).cut(
        _zcyl(SPK_X, SPK_Y, rs.SPK_CONE_D + 1.0, 0, 10))
    return {"foam_mic": rings, "foam_spk": gasket}


def board_screws():
    """M2 x 4 board screws (head under the PCB, shaft up into the standoff)."""
    xiao, _ = screw_holes()
    d, length = BOARD_SCREW
    out = None
    for x, y in xiao:
        s_ = _zcyl(x, y, 3.8, Z_PCB_F - 1.3, Z_PCB_F).union(_zcyl(x, y, d, Z_PCB_F, Z_PCB_F + length))
        out = s_ if out is None else out.union(s_)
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
    """Every non-printed part in place (desk frame), for renders: boards, speaker, plugs, foam, screws, inserts."""
    import hardware as hw_
    with voice():
        out = {f"board_{k}": v for k, v in board().items()}
        out.update({f"spk_{k}": v for k, v in speaker().items()})
        out["plug"] = plug()
        out.update(foam())
        out["board_screws"] = board_screws()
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
