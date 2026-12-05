"""Plinth (two pieces) and the board -> desk transform. Desk frame: X right (seen from the front), Y toward the back,
Z up, desk at Z = 0, plinth centred on X = 0.

The slab leans back TILT degrees. Its tongue drops into an angled slot and is held by two M3x12 button-head screws
driven up from below (counterbored) into heat-set inserts in the tongue. The plinth is narrower than the slab (about 70 %), so
the slab's ends overhang it.

Two pieces, so every cable and part is enclosed:
- body: the visible part (top, four walls, the tongue slot) and every mount and channel. Its underside is a rebate
  inside a RIM-wide rim; all cavities open into the rebate, so the body prints top-down with no supports and every
  part drops in from below.
- base: a flat floor that fills the rebate, flush with the rim, held by M3 button-head screws (heads in counterbores
  with stacked bridges) into heat-set inserts in the body. The seam is on the underside only. Feet sit in the base.

Inside, the ribbon (USB-C power) and the light-sensor lead come down one passage from the slot floor. The ribbon runs
back in a tunnel to the back face: by default to an eared panel-mount USB-C socket whose flange is captured in a slot
behind the back wall (REAR_EXIT "port"), or straight out through a slot with a strain-relief wave (REAR_EXIT "cable",
for a continuous flat cable). The lead turns
forward to the sensor pocket, where the VEML7700 board slides into guides behind the window and the base holds it.
"""
import math

import cadquery as cq

import board as b
import hardware as hw
import slab as s

T = math.radians(b.TILT)
P_W = 108.0                           # plinth width (the slab is 150.65)
P_D0, P_D1 = -35.0, 58.0             # plinth depth (Y); deep at the back so a tap can't tip it
P_H = 30.0
P_R, BED_CH = 4.0, 0.6
RECESS = 3.0                          # how far the slab's front-bottom edge sits below the plinth top
SLAB_FRONT_Y = -16.0                  # desk Y of the slab's front-bottom edge
SLOT_CLR = 0.2

# M3x12 button-head screws from below into the tongue inserts (reached with the base off). BITE: how far the screw
# runs past the tongue's bottom face, so it threads through the whole insert and 1 mm on into the tip relief.
SCREW_L = 12.0
BITE = hw.INSERT_LEN + 1.0
CBORE_D, SCREW_CLR_D = 6.5, hw.M3_CLR_D   # counterbore along the screw axis, flat floor square to it

# base: fills the rebate inside the rim, its underside flush with the rim
# 4 mm so a button head in its 2 mm counterbore still has 2 mm of plastic under it
BASE_T, RIM, BASE_CLR = hw.BH_CBORE_H + hw.MIN_UNDER_HEAD, 3.0, 0.2
REBATE_R = P_R - RIM
# base screws: M3x10 button head (ISO 7380) up through the base into M3 x 5 mm OD heat-set inserts in the body. The
# head sits in a flat counterbore (stacked bridges above it, so it prints without supports); the screw passes 2 mm of
# base, the whole 6 mm insert, and 2 mm into the tip relief beyond it (1 mm short of the relief's end).
BS_L = 10.0
BS_CLR_D = hw.M3_CLR_D
BS_CBORE_D, BS_CBORE_H = hw.BH_CBORE_D, hw.BH_CBORE_H
BS_INSERT_D, BS_INSERT_L = hw.INSERT_HOLE_D, hw.INSERT_HOLE_L
BASE_SCREWS = [(-48.2, -27.0), (-48.2, 48.0), (48.3, 2.0), (48.3, 30.0), (0.0, -14.0), (8.0, 48.0)]
# the side screws sit too near the rebate's edge for a counterbore: the base grows a round lug round each (and the rim
# a matching notch), so every counterbore keeps BS_LUG_WALL of base round it
BS_LUG_WALL = 1.0
INSERT_WALL = hw.INSERT_WALL          # min solid around each insert hole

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
REAR_EXIT = "port"                    # "port": panel-mount USB-C socket (default); "cable": continuous flat cable
EXIT_CLR = 0.5                        # cable slot: ribbon + this a side; height ribbon + 0.4
SR_LEN, SR_H, SR_BITE, SR_PITCH, SR_TOOTH = 24.0, 6.0, 1.5, 7.0, 3.0   # strain relief wave (cable mode)
# panel-mount USB-C socket (port mode): the Premier Cable eared Type-C socket overmold that Adafruit sells as 4053 /
# 4056 (drawing PCM-A-002): flange 28 x 8.5 with M3 ears 20 mm apart, overmold 13 wide, 40.5 from the flange face to
# the end of the cable boot, cable OD 4.5. Ears horizontal; the flange drops into a slot behind the back wall (the two
# supplied screws are left out) and the base holds it from below. Flange thickness and overmold height are not on the
# drawing: estimates, measure on arrival.
PORT_X = 37.0                         # socket centre: 2 mm left of the passage, so the flange clears the wall
PORT_FLANGE = (28.0, 8.5, 3.0)        # W (X), H (Z), T (Y; estimate)
PORT_EAR_DX = 20.0
PORT_BODY = (13.0, 8.0, 40.5 - 3.0)   # overmold + boot behind the flange: W (X), H (Z; estimate), L (Y)
PORT_CABLE_D = 4.5
PORT_OPEN = (12.8, 7.2)               # back-wall opening: lets a plug's overmold in so it mates fully
PORT_WALL = 1.6                       # back wall in front of the flange
PORT_CLR = 0.3
PORT_TUN_X0 = 30.0                    # port-mode tunnel / slack bay left edge (2 mm off the weight pocket)
SLACK_Y0 = -6.0                       # slack bay for the round cable's spare length, in front of the overmold
SLACK_H = 10.0

# light sensor: Ryan's Adafruit-layout VEML7700 breakout, outline 16.5 x 16.6 (2026-12-04); the other numbers are
# scaled from his photo and taken as final (Ryan, 2026-12-04). All parts on the top side, which faces the window. The board slides up into side guides,
# header edge down, and its bottom edge rests on the base. The two top-corner holes are not used: pins or screws
# through them run along Y, which fights the slide-in, and a screwdriver can't reach into the 12 mm-deep pocket.
SENS_BOARD = (16.5, 16.6, 1.6)        # W (X), H (Z), T (Y; standard 1.6 PCB)
SENS_ELEM_DX = 9.75 - SENS_BOARD[0] / 2   # sensing element 9.75 from the left edge (seen from the front): +1.5
SENS_ELEM_DZ = 8.3                    # ... and 8.3 up from the bottom edge
SENS_ELEM_TOL = 1.0                   # the window still sees the element if it is off by this much
SENS_PART_H = 1.5                     # tallest top-side part (regulator, sensor package)
SENS_HEADER_Z = 2.2                   # 5-hole header row (VIN 3Vo GND SCL SDA, 2.54 pitch) above the bottom edge
SENS_HOLES = (2.5, 2.5)               # top-corner holes: diameter, centre inset from top and side (not used)
SENS_CLR = 0.3                        # board -> guide, each side (X) and front/back (Y); 0.5 over its top edge
SENS_GAP = SENS_PART_H + 0.3          # front wall -> board front face
# The guides hold the board by its edges. Behind it (bare back face) they overlap 1.5; in front (parts side) only
# SENS_LIP, because the two capacitors at the left edge sit 1.3 in from it and the resistor network on the right 2.7 in.
SENS_LEDGE = 1.5                      # guide overlap on the back face, each side
SENS_LIP = 0.8                        # guide overlap on the parts side, each side
SENS_PARTS_IN = (1.3, 2.7)            # nearest top-side parts, in from the left / right edge (seen from the front)
SENS_POCKET_D = 12.0                  # pocket depth (Y) from the front wall: board + wire bend room
SENS_WIN_D = 2 * (SENS_ELEM_TOL + 1.0)   # 4.0: element +-1 mm, plus a 1 mm margin
FRONT_WALL = 1.6
SENS_Y0 = P_D0 + FRONT_WALL           # front wall inner face
SENS_WIN_X = SENS_ELEM_DX
SENS_WIN_Z = BASE_T + SENS_ELEM_DZ
SENS_Z1 = BASE_T + SENS_BOARD[1] + 0.5

# ballast (closed by the base): main pocket, plus a front-left pocket under the slot that moves the centre of mass
# forward (away from the rear-foot pivot)
W_POCKET = (-50.4, 28.0, -2.0, 44.0, 24.0)    # X0, X1, Y0, Y1, Z1 (6 mm roof; 3.6 mm side wall)
W_FRONT = (-44.0, -32.0, -30.0, -6.0, 12.0)   # clear of the base insert, the tongue-screw counterbore and the slot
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


def lug_r():
    """Radius of the base's lug round a screw (the rim's notch is BASE_CLR bigger)."""
    return BS_CBORE_D / 2 + BS_LUG_WALL


def lug_screws():
    """Base screws whose counterbore would come within BS_LUG_WALL of the rebate's edge."""
    x0, x1, y0, y1 = rebate()
    return [(x, y) for x, y in BASE_SCREWS
            if min(x - x0, x1 - x, y - y0, y1 - y) - BASE_CLR < lug_r()]


def _rebate_box(clr, z0, z1):
    x0, x1, y0, y1 = rebate()
    r = _box(x0 + clr, x1 - clr, y0 + clr, y1 - clr, z0, z1).edges("|Z").fillet(max(REBATE_R - clr, 0.3))
    for x, y in lug_screws():
        r = r.union(_zcyl(x, y, 2 * (lug_r() + BASE_CLR - clr), z0, z1))
    return r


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
    """Panel-mount socket envelope: flange, overmold + boot, a stub of its cable (port mode)."""
    fw, fh, ft = PORT_FLANGE
    bw, bh, bl = PORT_BODY
    zc = BASE_T + fh / 2
    y1 = P_D1 - PORT_WALL
    flange = _box(PORT_X - fw / 2, PORT_X + fw / 2, y1 - ft, y1, zc - fh / 2, zc + fh / 2)
    body = _box(PORT_X - bw / 2, PORT_X + bw / 2, y1 - ft - bl, y1 - ft + 0.01, zc - bh / 2, zc + bh / 2)
    r = PORT_CABLE_D / 2
    cable = _box(PORT_X - r, PORT_X + r, y1 - ft - bl - 6.0, y1 - ft - bl + 0.01, zc - r, zc + r)
    return flange.union(body).union(cable)


def port_y0():
    """Front end of the socket's overmold (where its cable leaves)."""
    return P_D1 - PORT_WALL - PORT_FLANGE[2] - PORT_BODY[2]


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
    gy = SENS_Y0 + SENS_GAP
    p = p.cut(_box(-w / 2 + SENS_LIP, w / 2 - SENS_LIP, SENS_Y0, gy, Z_CAV, SENS_Z1))          # in front: parts room
    p = p.cut(_box(-w / 2 + SENS_LEDGE, w / 2 - SENS_LEDGE, gy, SENS_Y0 + SENS_POCKET_D, Z_CAV, SENS_Z1))
    c = SENS_CLR
    p = p.cut(_box(-w / 2 - c, w / 2 + c, gy - c, gy + t + c, Z_CAV, SENS_Z1))
    p = p.cut(_cyl_axis(SENS_WIN_D / 2, FRONT_WALL + 2, cq.Vector(SENS_WIN_X, P_D0 - 1, SENS_WIN_Z),
                        cq.Vector(0, 1, 0)))
    # sensor lead: turns forward out of the passage foot and across into the sensor pocket
    p = p.cut(_box(w / 2 - SENS_LEDGE - 2.0, gx, LEAD_BAND_Y[0], LEAD_BAND_Y[1], Z_CAV, BASE_T + LEAD_GROOVE_H))
    # ribbon tunnel back from the passage foot
    if REAR_EXIT == "cable":
        p = p.cut(_box(gx - TUN_W / 2, gx + TUN_W / 2, TUN_Y0, P_D1 - RIM, Z_CAV, BASE_T + TUN_H))
        # slot through the back rim, open to the rebate (the cable drops in from below; the base's tab closes it)
        p = p.cut(_box(gx - s.RIBBON_W / 2 - EXIT_CLR, gx + s.RIBBON_W / 2 + EXIT_CLR, P_D1 - RIM - 1, P_D1 + 1,
                       -1, BASE_T + s.RIBBON_T + 0.4))
        # strain relief: a taller run with one tooth hanging from the roof (the base brings up two more)
        y0, y1, yc = sr_zone()
        p = p.cut(_box(gx - TUN_W / 2, gx + TUN_W / 2, y0, y1, Z_CAV, BASE_T + SR_H))
        p = p.union(_box(gx - TUN_W / 2 - 0.01, gx + TUN_W / 2 + 0.01, yc - SR_TOOTH / 2, yc + SR_TOOTH / 2,
                         BASE_T + SR_H / 2 - SR_BITE / 2, BASE_T + SR_H + 0.01))
    else:
        cl = PORT_CLR
        fw, fh, ft = PORT_FLANGE
        bw, bh, _ = PORT_BODY
        zc = BASE_T + fh / 2
        y1 = P_D1 - PORT_WALL
        # flange slot right behind the back wall, open to the rebate
        p = p.cut(_box(PORT_X - fw / 2 - cl, PORT_X + fw / 2 + cl, y1 - ft - cl, y1, Z_CAV, zc + fh / 2 + cl))
        # overmold pocket
        p = p.cut(_box(PORT_X - bw / 2 - cl, PORT_X + bw / 2 + cl, port_y0() - 0.5, y1 - ft, Z_CAV,
                       zc + bh / 2 + cl))
        # round cable: tunnel from the passage foot to the overmold, with a slack bay for its spare length
        tx1 = gx + TUN_W / 2
        p = p.cut(_box(PORT_TUN_X0, tx1, TUN_Y0, port_y0(), Z_CAV, BASE_T + PORT_CABLE_D + 0.5))
        p = p.cut(_box(PORT_TUN_X0, tx1, SLACK_Y0, port_y0(), Z_CAV, BASE_T + SLACK_H))
        # opening for the plug (its overmold goes in, so the plug mates fully whatever the wall)
        ow, oh = PORT_OPEN
        p = p.cut(_box(PORT_X - ow / 2, PORT_X + ow / 2, y1 - 0.5, P_D1 + 1, zc - oh / 2, zc + oh / 2)
                  .edges("|Y").fillet(oh / 2 - 0.01))
    # weight pocket
    for x0, x1, wy0, wy1, wz1 in (W_POCKET, W_FRONT):
        p = p.cut(_box(x0, x1, wy0, wy1, Z_CAV, wz1))
    # heat-set inserts for the base screws, with a tip relief beyond each
    for x, y in BASE_SCREWS:
        p = p.cut(_zcyl(x, y, BS_INSERT_D, BASE_T - 0.01, BASE_T + BS_INSERT_L))
        p = p.cut(_zcyl(x, y, hw.TIP_RELIEF_D, BASE_T, BASE_T + BS_INSERT_L + hw.TIP_RELIEF_L))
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
        pl = pl.cut(base_screw_hole(x, y))
    for x, y in feet():
        pl = pl.cut(_zcyl(x, y, FOOT_D, -1, FOOT_H))
    return pl


def base_screw_hole(x, y):
    """Button-head seat through the base: clearance hole, flat counterbore from the underside, and two stacked
    bridge layers (a slot the clearance-hole width, then a square), so the counterbore's roof prints without supports
    with the base on its underside."""
    c, dc, hc, lay = BS_CLR_D, BS_CBORE_D, BS_CBORE_H, hw.BRIDGE_LAYER
    h = _zcyl(x, y, c, -1, BASE_T + 1).union(_zcyl(x, y, dc, -1, hc))
    h = h.union(_box(x - dc / 2, x + dc / 2, y - c / 2, y + c / 2, hc - 0.01, hc + lay))
    return h.union(_box(x - c / 2, x + c / 2, y - c / 2, y + c / 2, hc - 0.01, hc + 2 * lay))


def build():
    return {"plinth": body(), "base": base()}
