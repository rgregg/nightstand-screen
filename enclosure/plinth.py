"""Plinth (two pieces) and the board -> desk transform. Desk frame: X right (seen from the front), Y toward the back,
Z up, desk at Z = 0, plinth centred on X = 0.

The slab leans back TILT degrees. Its tongue drops into an angled slot and is held by two M3x12 screws driven up
from below (counterbored) into heat-set inserts in the tongue. The plinth is narrower than the slab (about 70 %), so
the slab's ends overhang it.

Two pieces, so every cable and part is enclosed:
- body: the visible part (top, four walls, the tongue slot) and every mount and channel. Its underside is a rebate
  inside a RIM-wide rim; all cavities open into the rebate, so the body prints top-down with no supports and every
  part drops in from below.
- base: a flat floor that fills the rebate, flush with the rim, held by countersunk M3 screws into heat-set inserts
  in the body. The seam is on the underside only. Feet sit in the base.

Inside, the ribbon (USB-C power) and the light-sensor lead come down one passage from the slot floor. The ribbon runs
back in a tunnel to the back face: either straight out through a slot with a strain-relief wave (REAR_EXIT "cable",
for a continuous flat cable), or to a panel-mount USB-C socket captured in a pocket (REAR_EXIT "port"). The lead turns
forward to the sensor pocket, where the VEML7700 board slides into guides behind the window and the base holds it.
"""
import math

import cadquery as cq

import board as b
import slab as s

T = math.radians(b.TILT)
P_W = 108.0                           # plinth width (the slab is 150.65)
P_D0, P_D1 = -35.0, 58.0             # plinth depth (Y); deep at the back so a tap can't tip it
P_H = 30.0
P_R, BED_CH = 4.0, 0.6
RECESS = 3.0                          # how far the slab's front-bottom edge sits below the plinth top
SLAB_FRONT_Y = -16.0                  # desk Y of the slab's front-bottom edge
SLOT_CLR = 0.2

# screws from below into the tongue inserts (reached with the base off)
SCREW_L, BITE = 12.0, 5.5
CBORE_D, SCREW_CLR_D = 6.5, 3.4

# base: fills the rebate inside the rim, its underside flush with the rim
BASE_T, RIM, BASE_CLR = 3.0, 3.0, 0.2
REBATE_R = P_R - RIM
# base screws: M3x8 countersunk (ISO 10642) up through the base into M3 heat-set inserts in the body
BS_L = 8.0
BS_CLR_D, BS_CSK_D = 3.4, 6.4         # clearance; countersink diameter at the base underside (90 deg)
BS_INSERT_D, BS_INSERT_L = 4.0, 6.0   # same insert hole as the tongue
BASE_SCREWS = [(-48.2, -27.0), (-48.2, 48.0), (48.2, 2.0), (48.2, 30.0), (0.0, -14.0), (8.0, 48.0)]
INSERT_WALL = 1.5                     # min solid around each base insert

# cable passage, slot floor -> rebate: the channel's width, the tongue's full thickness (passes a USB-C plug head)
PASS_CLR = 0.3
# ribbon tunnel (ribbon 9 x 1.2 plus 0.8 a side) from the passage foot to the back
TUN_W = s.RIBBON_W + 1.6
TUN_H = 3.0
LEAD_GROOVE_H = 3.0
LEAD_BAND_Y = (-29.0, -24.0)          # lead: in front of the tongue screws, across into the sensor pocket
TUN_Y0 = LEAD_BAND_Y[0]               # the ribbon tunnel starts here so the lead band can join it
Z_CAV = BASE_T - 0.01                 # cavities start at the base's top face, so none breaks through the rim

# rear exit
REAR_EXIT = "cable"                   # "cable": continuous flat cable out a slot; "port": panel-mount USB-C socket
EXIT_CLR = 0.5                        # cable slot: ribbon + this a side; height ribbon + 0.4
SR_LEN, SR_H, SR_BITE, SR_PITCH, SR_TOOTH = 24.0, 6.0, 1.5, 7.0, 3.0   # strain relief wave (cable mode)
# panel-mount USB-C socket (port mode). Placeholder sizes until the part is chosen: an overmolded female body with
# the receptacle shell sticking out of its face; the body shoulders on the back wall's inside and its back end stops
# on the tunnel's shoulders, the base holds it from below.
PORT_W, PORT_T, PORT_L = 12.5, 6.5, 16.0
RECEPT_W, RECEPT_H = 8.94, 3.26
PORT_WALL = 1.2                       # back wall at the socket = how far the receptacle shell sticks out
PORT_CLR = 0.2

# light sensor (VEML7700 breakout, Adafruit 4162 size): slides up into side guides behind the window, chip side
# forward; its bottom edge rests on the base. Lead soldered to the pads (no header pins).
SENS_BOARD = (25.4, 17.8, 1.6)        # W (X), H (Z), T (Y)
SENS_CHIP_DZ = 8.9                    # chip centre above the board's bottom edge (placeholder: board centre)
SENS_GAP = 1.2                        # front wall -> board front face (room for the chip)
SENS_LEDGE = 1.5                      # guide depth each side
SENS_POCKET_D = 12.0                  # pocket depth (Y) from the front wall: board + wire bend room
SENS_WIN_D = 3.0
FRONT_WALL = 1.6
SENS_Y0 = P_D0 + FRONT_WALL           # front wall inner face
SENS_WIN_Z = BASE_T + SENS_CHIP_DZ
SENS_Z1 = BASE_T + SENS_BOARD[1] + 0.5

# weight pocket (closed by the base)
W_POCKET = (-47.0, 28.0, -2.0, 42.0, 24.0)    # X0, X1, Y0, Y1, Z1 (6 mm roof)
FEET = [(-38.0, -24.0), (38.0, -24.0), (-38.0, 47.0), (38.0, 47.0)]
FOOT_D, FOOT_H = 10.0, 1.0


def _m(R, t):
    return cq.Matrix([[R[0][0], R[0][1], R[0][2], t[0]],
                      [R[1][0], R[1][1], R[1][2], t[1]],
                      [R[2][0], R[2][1], R[2][2], t[2]],
                      [0.0, 0.0, 0.0, 1.0]])


# board x -> -X (the board frame is seen from the back), board y -> up the tilted slab, board z -> back-down
_R = [[-1.0, 0.0, 0.0],
      [0.0, math.sin(T), math.cos(T)],
      [0.0, math.cos(T), -math.sin(T)]]


def _apply(R, p):
    return [sum(R[i][j] * p[j] for j in range(3)) for i in range(3)]


_P = (b.CX, s.OY0, s.Z_F)                                  # slab front-bottom edge, centre (board frame)
_target = (0.0, SLAB_FRONT_Y, P_H - RECESS)
_t = [_target[i] - _apply(_R, _P)[i] for i in range(3)]


def to_desk_pt(p):
    q = _apply(_R, p)
    return cq.Vector(q[0] + _t[0], q[1] + _t[1], q[2] + _t[2])


def to_desk(wp):
    # same as _R: 180 deg about Z, then (270 - TILT) deg about X, then the offset
    sh = (wp.val().rotate(cq.Vector(0, 0, 0), cq.Vector(0, 0, 1), 180)
          .rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 270.0 - b.TILT)
          .translate(cq.Vector(*_t)))
    return cq.Workplane(obj=sh)


def desk_dir(v):
    return cq.Vector(*_apply(_R, v))


def _box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def _board_box(x0, x1, y0, y1, z0, z1):
    return to_desk(s._box(x0, x1, y0, y1, z0, z1))


def _screw_axes():
    """(start on the tongue's bottom face, unit direction down into the plinth) per insert, desk frame."""
    down = desk_dir((0, -1, 0))
    return [(to_desk_pt((x, s.TONGUE_Y0, s.INSERT_Z)), down) for x in s.INSERT_X]


def _cyl_axis(r, length, start, d):
    return cq.Workplane(obj=cq.Solid.makeCylinder(r, length, start, d))


def _zcyl(x, y, d, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(z1 - z0)


def rebate():
    """Inner footprint of the base (the body's rebate), as (x0, x1, y0, y1)."""
    return (-P_W / 2 + RIM, P_W / 2 - RIM, P_D0 + RIM, P_D1 - RIM)


def _rebate_box(clr, z0, z1):
    x0, x1, y0, y1 = rebate()
    return _box(x0 + clr, x1 - clr, y0 + clr, y1 - clr, z0, z1).edges("|Z").fillet(max(REBATE_R - clr, 0.3))


def groove_x():
    return to_desk_pt(((s.CHAN_X0 + s.CHAN_X1) / 2, 0, 0)).x


def lead_foot():
    """Where the lead leaves the cable passage onto the base (desk frame, Z = BASE_T)."""
    a = to_desk_pt((s.LEAD_CX, s.TONGUE_Y0, (s.LEAD_Z0 + s.LEAD_Z1) / 2))
    d = desk_dir((0, -1, 0))
    return a + d * ((BASE_T - a.z) / d.z)


def feet():
    return list(FEET)


def sensor_board_box():
    """The VEML7700 board in its guides (desk frame)."""
    w, h, t = SENS_BOARD
    y = SENS_Y0 + SENS_GAP
    return _box(-w / 2, w / 2, y, y + t, BASE_T, BASE_T + h)


def port_box():
    """Panel-mount socket envelope: body + receptacle shell through the back wall (port mode)."""
    gx, zc = groove_x(), BASE_T + PORT_T / 2
    y1 = P_D1 - PORT_WALL
    body = _box(gx - PORT_W / 2, gx + PORT_W / 2, y1 - PORT_L, y1, BASE_T, BASE_T + PORT_T)
    rec = (_box(gx - RECEPT_W / 2, gx + RECEPT_W / 2, y1 - 0.01, P_D1, zc - RECEPT_H / 2, zc + RECEPT_H / 2)
           .edges("|Y").fillet(RECEPT_H / 2 - 0.01))                 # USB-C shell is a stadium
    return body.union(rec)


def sr_zone():
    """Strain-relief wave zone (cable mode): (y0, y1, centre)."""
    y1 = P_D1 - RIM - 3.0
    return y1 - SR_LEN, y1, y1 - SR_LEN / 2


def body():
    p = (cq.Workplane("XY").box(P_W, P_D1 - P_D0, P_H, centered=False).translate((-P_W / 2, P_D0, 0))
         .edges("|Z").fillet(P_R).faces(">Z").edges().fillet(P_R - 0.5).faces("<Z").edges().chamfer(BED_CH))
    # rebate for the base
    p = p.cut(_rebate_box(0.0, -1, BASE_T))
    # slot for the tongue, run on up through the top so the slab's bottom edge sinks RECESS into the plinth
    c = SLOT_CLR
    p = p.cut(_board_box(s.TONGUE_X0 - c, s.TONGUE_X1 + c, s.TONGUE_Y0 - c, s.OY0 + 1.0,
                         s.TONGUE_Z0 - c, s.TONGUE_Z1 + c))
    p = p.cut(_board_box(s.OX0 - c, s.OX1 + c, s.OY0 - c, s.OY0 + 40.0, s.Z_F - c, s.Z_BO + c))
    # cable passage: the tongue's channel width, the slot's full thickness, straight down (along the slab) to the
    # rebate; the tongue covers its top
    p = p.cut(_board_box(s.CHAN_X0 - PASS_CLR, s.CHAN_X1 + PASS_CLR, s.TONGUE_Y0 - 60.0, s.TONGUE_Y0 + 0.5,
                         s.TONGUE_Z0 - c, s.TONGUE_Z1 + c))
    gx = groove_x()
    # tongue screws: clearance hole below the slot floor, counterbore down into the rebate
    for start, d in _screw_axes():
        p = p.cut(_cyl_axis(SCREW_CLR_D / 2, 60, start, d))
        p = p.cut(_cyl_axis(CBORE_D / 2, 60, start + d * (SCREW_L - BITE), d))
    # light sensor: pocket (narrower than the board) + side guides, window through the front wall
    w, h, t = SENS_BOARD
    p = p.cut(_box(-w / 2 + SENS_LEDGE, w / 2 - SENS_LEDGE, SENS_Y0, SENS_Y0 + SENS_POCKET_D, Z_CAV, SENS_Z1))
    gy = SENS_Y0 + SENS_GAP
    p = p.cut(_box(-w / 2 - 0.3, w / 2 + 0.3, gy - 0.2, gy + t + 0.2, Z_CAV, SENS_Z1))
    p = p.cut(_cyl_axis(SENS_WIN_D / 2, FRONT_WALL + 2, cq.Vector(0, P_D0 - 1, SENS_WIN_Z), cq.Vector(0, 1, 0)))
    # sensor lead: turns forward out of the passage foot and across into the sensor pocket
    p = p.cut(_box(w / 2 - SENS_LEDGE - 2.0, gx, LEAD_BAND_Y[0], LEAD_BAND_Y[1], Z_CAV, BASE_T + LEAD_GROOVE_H))
    # ribbon tunnel back from the passage foot
    p = p.cut(_box(gx - TUN_W / 2, gx + TUN_W / 2, TUN_Y0, P_D1 - RIM, Z_CAV, BASE_T + TUN_H))
    if REAR_EXIT == "cable":
        # slot through the back rim, open to the rebate (the cable drops in from below; the base's tab closes it)
        p = p.cut(_box(gx - s.RIBBON_W / 2 - EXIT_CLR, gx + s.RIBBON_W / 2 + EXIT_CLR, P_D1 - RIM - 1, P_D1 + 1,
                       -1, BASE_T + s.RIBBON_T + 0.4))
        # strain relief: a taller run with one tooth hanging from the roof (the base brings up two more)
        y0, y1, yc = sr_zone()
        p = p.cut(_box(gx - TUN_W / 2, gx + TUN_W / 2, y0, y1, Z_CAV, BASE_T + SR_H))
        p = p.union(_box(gx - TUN_W / 2 - 0.01, gx + TUN_W / 2 + 0.01, yc - SR_TOOTH / 2, yc + SR_TOOTH / 2,
                         BASE_T + SR_H / 2 - SR_BITE / 2, BASE_T + SR_H + 0.01))
    else:
        # socket pocket, receptacle opening through the thin back wall, taller tunnel run-in for the socket's cable
        cl = PORT_CLR
        y1 = P_D1 - PORT_WALL
        p = p.cut(_box(gx - PORT_W / 2 - cl, gx + PORT_W / 2 + cl, y1 - PORT_L - cl, y1, Z_CAV,
                       BASE_T + PORT_T + cl))
        p = p.cut(_box(gx - TUN_W / 2, gx + TUN_W / 2, y1 - PORT_L - 15.0, y1 - PORT_L, Z_CAV, BASE_T + PORT_T))
        zc, rc = BASE_T + PORT_T / 2, 0.25
        p = p.cut(_box(gx - RECEPT_W / 2 - rc, gx + RECEPT_W / 2 + rc, y1 - 1, P_D1 + 1,
                       zc - RECEPT_H / 2 - rc, zc + RECEPT_H / 2 + rc).edges("|Y").fillet(RECEPT_H / 2 + rc - 0.01))
    # weight pocket
    x0, x1, wy0, wy1, wz1 = W_POCKET
    p = p.cut(_box(x0, x1, wy0, wy1, Z_CAV, wz1))
    # heat-set inserts for the base screws
    for x, y in BASE_SCREWS:
        p = p.cut(_zcyl(x, y, BS_INSERT_D, BASE_T - 0.01, BASE_T + BS_INSERT_L))
    return p


def base():
    pl = _rebate_box(BASE_CLR, 0, BASE_T).faces("<Z").edges().chamfer(BED_CH)
    gx = groove_x()
    if REAR_EXIT == "cable":
        # tab that closes the cable slot below the cable, flush with the back face
        tab = _box(gx - s.RIBBON_W / 2 - EXIT_CLR + BASE_CLR, gx + s.RIBBON_W / 2 + EXIT_CLR - BASE_CLR,
                   P_D1 - RIM - 1.0, P_D1, 0, BASE_T)
        pl = pl.union(tab)
        # two strain-relief teeth either side of the roof tooth
        _, _, yc = sr_zone()
        for yt in (yc - SR_PITCH, yc + SR_PITCH):
            pl = pl.union(_box(gx - TUN_W / 2 + 0.2, gx + TUN_W / 2 - 0.2, yt - SR_TOOTH / 2, yt + SR_TOOTH / 2,
                               BASE_T - 0.01, BASE_T + SR_H / 2 + SR_BITE / 2))
    for x, y in BASE_SCREWS:
        pl = pl.cut(_zcyl(x, y, BS_CLR_D, -1, BASE_T + 1))
        h = (BS_CSK_D - BS_CLR_D) / 2
        pl = pl.cut(cq.Workplane(obj=cq.Solid.makeCone(BS_CSK_D / 2 + 0.5, BS_CLR_D / 2, h + 0.5,
                                                        cq.Vector(x, y, -0.5), cq.Vector(0, 0, 1))))
    for x, y in feet():
        pl = pl.cut(_zcyl(x, y, FOOT_D, -1, FOOT_H))
    return pl


def build():
    return {"plinth": body(), "base": base()}
