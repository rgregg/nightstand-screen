"""Plinth and the board -> desk transform. Desk frame: X right (seen from the front), Y toward the back, Z up,
desk at Z = 0, plinth centred on X = 0.

The slab leans back TILT degrees. Its tongue drops into an angled slot and is held by two M3x12 screws driven up
from the underside (counterbored) into heat-set inserts in the tongue. The ribbon (and the light-sensor lead) go
down a passage from the slot floor to an underside groove that leaves through a notch at the bottom of the back face.
"""
import math

import cadquery as cq

import board as b
import slab as s

T = math.radians(b.TILT)
P_W = s.OW + 2 * 6.0                 # plinth width
P_D0, P_D1 = -35.0, 50.0             # plinth depth (Y); deep at the back so a tap can't tip it
P_H = 30.0
P_R, BED_CH = 4.0, 0.6
RECESS = 3.0                          # how far the slab's front-bottom edge sits below the plinth top
SLAB_FRONT_Y = -16.0                  # desk Y of the slab's front-bottom edge
SLOT_CLR = 0.2

# screws from below into the tongue inserts
SCREW_L, BITE = 12.0, 5.5
CBORE_D, SCREW_CLR_D = 6.5, 3.4

# underside cable groove and rear notch
GROOVE_W, GROOVE_H = 13.0, 3.0

# light sensor (VEML7700 breakout, Adafruit 4162 defaults)
SENS_WIN_D, SENS_WIN_Z = 3.0, 9.0
SENS_BOARD = (25.4, 17.8)
SENS_HOLE_DX = 20.3
SENS_POCKET = (28.0, 8.0, 19.0)       # X, Y, Z (open to the underside)
FRONT_WALL = 1.6

LEAD_GROOVE, LEAD_GROOVE_H = 5.0, 3.0

# weight pocket (closed by a bottom plate) and feet
W_POCKET = (-59.0, 42.0, 4.0, 45.0, 21.0)     # X0, X1, Y0, Y1, Z1 (right end clear of the feet by the groove)
PLATE_T, PLATE_LIP = 2.0, 3.0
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


def plinth():
    p = (cq.Workplane("XY").box(P_W, P_D1 - P_D0, P_H, centered=False).translate((-P_W / 2, P_D0, 0))
         .edges("|Z").fillet(P_R).faces(">Z").edges().fillet(P_R - 0.5).faces("<Z").edges().chamfer(BED_CH))
    # slot for the tongue, run on up through the top so the slab's bottom edge sinks RECESS into the plinth
    c = SLOT_CLR
    p = p.cut(_board_box(s.TONGUE_X0 - c, s.TONGUE_X1 + c, s.TONGUE_Y0 - c, s.OY0 + 1.0,
                         s.TONGUE_Z0 - c, s.TONGUE_Z1 + c))
    p = p.cut(_board_box(s.OX0 - c, s.OX1 + c, s.OY0 - c, s.OY0 + 40.0, s.Z_F - c, s.Z_BO + c))
    # ribbon passage: from the tongue's channel straight down (along the slab) to the underside
    p = p.cut(_board_box(s.CHAN_X0 - 0.3, s.CHAN_X1 + 0.3, s.TONGUE_Y0 - 60.0, s.TONGUE_Y0 + 0.5,
                         s.CHAN_Z0 - 0.3, s.CHAN_Z1 + 0.3))
    # underside groove: from the passage's foot to the back face
    gx = to_desk_pt(((s.CHAN_X0 + s.CHAN_X1) / 2, 0, 0)).x
    foot = to_desk_pt(((s.CHAN_X0 + s.CHAN_X1) / 2, s.TONGUE_Y0 - 60.0, s.CHAN_Z0))
    p = p.cut(_box(gx - GROOVE_W / 2, gx + GROOVE_W / 2, min(foot.y, -20.0) - 2, P_D1 + 1, -1, GROOVE_H))
    # screws: clearance hole below the slot floor, counterbore from the underside
    for start, d in _screw_axes():
        p = p.cut(cq.Workplane(obj=cq.Solid.makeCylinder(SCREW_CLR_D / 2, 60, start, d)))
        cb_start = start + d * (SCREW_L - BITE)
        p = p.cut(cq.Workplane(obj=cq.Solid.makeCylinder(CBORE_D / 2, 60, cb_start, d)))
    # light sensor: pocket open to the underside, window through the front wall, two M2.5 pilot bosses
    sx, sy, sz = SENS_POCKET
    y0 = P_D0 + FRONT_WALL
    p = p.cut(_box(-sx / 2, sx / 2, y0, y0 + sy, -1, sz))
    p = p.cut(cq.Workplane(obj=cq.Solid.makeCylinder(SENS_WIN_D / 2, FRONT_WALL + 2,
                                                     cq.Vector(0, P_D0 - 1, SENS_WIN_Z), cq.Vector(0, 1, 0))))
    for x in (-SENS_HOLE_DX / 2, SENS_HOLE_DX / 2):
        boss = cq.Workplane(obj=cq.Solid.makeCylinder(2.5, 2.5, cq.Vector(x, y0 - 0.01, SENS_WIN_Z),
                                                      cq.Vector(0, 1, 0)))
        p = p.union(boss).cut(cq.Workplane(obj=cq.Solid.makeCylinder(1.05, 2.6, cq.Vector(x, y0 - 0.05,
                                                                                         SENS_WIN_Z),
                                                                     cq.Vector(0, 1, 0))))
    # sensor lead: passage from the tongue's lead channel down to the underside, then a groove to the sensor pocket
    p = p.cut(_board_box(s.LEAD_X0 - 0.3, s.LEAD_X1 + 0.3, s.TONGUE_Y0 - 60.0, s.TONGUE_Y0 + 0.5,
                         s.LEAD_Z0 - 0.3, s.LEAD_Z1 + 0.3))
    lf = lead_foot()
    p = p.cut(_box(-LEAD_GROOVE / 2, lf.x + LEAD_GROOVE / 2, lf.y - LEAD_GROOVE / 2, lf.y + LEAD_GROOVE / 2,
                   -1, LEAD_GROOVE_H))
    p = p.cut(_box(-LEAD_GROOVE / 2, LEAD_GROOVE / 2, y0 + sy - 1, lf.y + LEAD_GROOVE / 2, -1, LEAD_GROOVE_H))
    # weight pocket + recess for the bottom plate
    x0, x1, wy0, wy1, wz1 = W_POCKET
    p = p.cut(_box(x0, x1, wy0, wy1, -1, wz1))
    p = p.cut(_box(x0 - PLATE_LIP, x1 + PLATE_LIP, wy0 - PLATE_LIP, wy1 + PLATE_LIP, -1, PLATE_T))
    for x, y in _plate_screws():
        p = p.cut(cq.Workplane("XY").center(x, y).circle(1.3).extrude(PLATE_T + 6))
    for x, y in feet():
        p = p.cut(cq.Workplane("XY").center(x, y).circle(FOOT_D / 2).extrude(FOOT_H))
    return p


def lead_foot():
    """Where the sensor-lead passage meets the underside (desk frame, Z = 0)."""
    a = to_desk_pt((s.LEAD_XC, s.TONGUE_Y0, (s.LEAD_Z0 + s.LEAD_Z1) / 2))
    d = desk_dir((0, -1, 0))
    return a + d * (-a.z / d.z)


def groove_x():
    return to_desk_pt(((s.CHAN_X0 + s.CHAN_X1) / 2, 0, 0)).x


def feet():
    """Four feet: left pair near the corners; right pair just inboard of the cable groove."""
    gx = groove_x()
    xr = gx - GROOVE_W / 2 - FOOT_D / 2 - 1.5 if gx > 0 else P_W / 2 - 10
    xl = -P_W / 2 + 10 if gx > 0 else gx + GROOVE_W / 2 + FOOT_D / 2 + 1.5
    return [(x, y) for x in (xl, xr) for y in (P_D0 + 9, P_D1 - 10)]


def _plate_screws():
    x0, x1, wy0, wy1, _ = W_POCKET
    m = PLATE_LIP / 2
    return [(x0 - m, wy0 - m), (x1 + m, wy0 - m), (x1 + m, wy1 + m), (x0 - m, wy1 + m)]


def bottom_plate():
    x0, x1, wy0, wy1, _ = W_POCKET
    c = 0.2
    pl = _box(x0 - PLATE_LIP + c, x1 + PLATE_LIP - c, wy0 - PLATE_LIP + c, wy1 + PLATE_LIP - c, 0, PLATE_T)
    for x, y in _plate_screws():
        pl = pl.cut(cq.Workplane("XY").center(x, y).circle(1.7).extrude(PLATE_T + 1))
        pl = pl.cut(cq.Workplane("XY").center(x, y).circle(3.0).extrude(1.0))     # head recess from below
    return pl


def build():
    return {"plinth": plinth(), "bottom_plate": bottom_plate()}
