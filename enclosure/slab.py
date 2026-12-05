"""Slab: bezel (front, glass flush) + back cover, in the board frame (see board.py).

Layout (board frame, seen from the back, USB-C edge at x = 0):
- The board sits centred left/right with an 11 mm bay inside each short side. The USB side holds the right-angle
  plug and the ribbon's run down to the bottom; the other side leaves room for sideways connector plugs and keeps
  the bezel symmetric.
- An 11 mm bay below the board carries the ribbon (flat, in front of the PCB plane) and the P4 sensor lead inward
  to one shared channel in the tongue. The tongue, and so the plinth, is narrower than the slab.
- Bezel: front plate + walls to z = 0, plus a 1.2 mm lap-joint lip to z = 2 (as on the marina stand).
- Back cover: back plate (z 5.0-7.0, 0.5 mm over the 4.5 mm switches) + walls; posts clamp the PCB around its holes;
  flexure tabs over BOOT/RST; four M3x10 screws from the back into bezel bosses; the tongue hangs below it.
"""
import cadquery as cq

import board as b
import bezel_test_plate as tp
import hardware as hw

CLR, WALL = 0.3, 2.4
SIDE_BAY, BOTTOM_BAY = 11.0, 11.0
LIP_T, LIP_H, LIP_CLR = 1.2, 2.0, 0.2
FRONT_T = tp.FRONT_T
Z_F = b.Z_GLASS                       # front face (glass flush)
Z_SPLIT = 0.0                         # bezel / back cover split = PCB back face
BACK_T = 2.0
Z_BI = b.SW_H + 0.5                   # back plate inner face, 0.5 mm over the switches
Z_BO = Z_BI + BACK_T                  # back face
SLAB_T = Z_BO - Z_F
CORNER_R, BED_CH = 2.5, 0.6

# inner cavity and outline
IX0, IX1 = -CLR - SIDE_BAY, b.PCB_W + CLR + SIDE_BAY
IY0, IY1 = -CLR - BOTTOM_BAY, b.PCB_H + CLR
OX0, OX1, OY0, OY1 = IX0 - WALL, IX1 + WALL, IY0 - WALL, IY1 + WALL
OW, OH = OX1 - OX0, OY1 - OY0
OCX, OCY = (OX0 + OX1) / 2, (OY0 + OY1) / 2

# flat right-angle USB-C cable (parameters until the cable arrives)
PLUG_L, PLUG_W, PLUG_T = 8.0, 12.0, 6.5     # head: out from the board edge, along the edge, thickness
PLUG_ZC = 1.65                              # receptacle assumed on the back of the PCB (z 0..3.3)
RIBBON_W, RIBBON_T = 9.0, 1.2
RIB_Z0 = -3.0                               # ribbon runs flat in front of the PCB plane, z -3.0 .. -1.8
# shared channel down through the bezel's bottom wall and the tongue: ribbon below, sensor lead on top of it
CHAN_X0, CHAN_X1 = 16.0, 29.0
CHAN_Z0, CHAN_Z1 = -3.4, 1.2
RIB_XC = (CHAN_X0 + CHAN_X1) / 2 - 1.0

# light-sensor lead: from the P4 plug down into the shared channel, above the ribbon
LEAD_XC = sum(b.P4_X) / 2
LEAD_W, LEAD_Z0, LEAD_Z1 = 4.0, -1.3, 0.9   # lead stand-in
LEAD_CX = CHAN_X1 - 1.0 - LEAD_W / 2        # where it lies in the channel

# screws: bezel bosses with 2.6 mm pilots, M3x10 from the back, heads recessed in the back plate
BOSS_D, PILOT_D, CLEAR_D, HEAD_D = 7.0, 2.6, 3.4, 6.2
SCREW_L = 10.0
HEAD_SEAT = Z_BI                            # head pocket floor
BOSSES = [(IX0 + 5.5, b.PCB_H - 8.0), (IX1 - 5.5, b.PCB_H - 8.0),
          (b.CX - 22.0, IY0 + 4.0), (b.CX + 22.0, IY0 + 4.0)]     # lower pair inboard, clear of the ribbon
SKIN = 0.6                                  # material left in front of the pilot hole

# PCB clamp posts on the back cover
POST_D, PEG_REL_D = 6.0, 3.2

# BOOT/RST flexure tabs
TAB_W, TAB_L, TAB_SLOT, PIN_D = 5.5, 8.0, 0.8, 1.5

# tongue (part of the back cover)
TONGUE_X0 = CHAN_X0 - 3.0                   # 3 mm wall beside the channel; symmetric about the board centre
TONGUE_X1 = 2 * b.CX - TONGUE_X0
TONGUE_Z0, TONGUE_Z1 = -5.0, Z_BO
TONGUE_D = 10.0
TONGUE_GAP = 0.2
TONGUE_Y1 = OY0                              # top of the tongue = slab bottom face
TONGUE_Y0 = OY0 - TONGUE_D
INSERT_D, INSERT_L = hw.INSERT_HOLE_D, hw.INSERT_HOLE_L   # M3 x 5 mm OD heat-set inserts (hardware.py)
INSERT_X = (b.CX - 27.0, b.CX + 27.0)      # >= 2 mm of wall from the channel
INSERT_Z = (TONGUE_Z0 + TONGUE_Z1) / 2
TONGUE = (TONGUE_X1 - TONGUE_X0, TONGUE_D, TONGUE_Z1 - TONGUE_Z0)
TONGUE_CHAN_OPEN = True                     # channel open on the tongue's front face (see back())


def _box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def _rrect(w, h, z0, z1, r, cx=OCX, cy=OCY):
    s = cq.Workplane("XY").workplane(offset=z0).center(cx, cy).rect(w, h).extrude(z1 - z0)
    return s.edges("|Z").fillet(r) if r > 0 else s


def _cyl(x, y, d, z0, z1):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(d / 2).extrude(z1 - z0)


def bezel():
    outer = _rrect(OW, OH, Z_F, Z_SPLIT, CORNER_R)
    outer = outer.faces("<Z").edges().chamfer(BED_CH)
    inner = _rrect(OW - 2 * WALL, OH - 2 * WALL, Z_F + FRONT_T, Z_SPLIT + 1, CORNER_R - 1.0 if CORNER_R > 1.2 else 0)
    s = outer.cut(inner)
    # lap-joint lip: outer LIP_T of the wall continues to z = LIP_H
    lip = _rrect(OW, OH, Z_SPLIT, Z_SPLIT + LIP_H, CORNER_R).cut(
        _rrect(OW - 2 * LIP_T, OH - 2 * LIP_T, Z_SPLIT - 1, Z_SPLIT + LIP_H + 1, CORNER_R - LIP_T))
    s = s.union(lip)
    # glass opening
    win = (cq.Workplane("XY").workplane(offset=Z_F - 1).center(b.CX, b.CY)
           .rect(tp.WIN_W, tp.WIN_H).extrude(FRONT_T + 2).edges("|Z").fillet(tp.WIN_R))
    s = s.cut(win)
    s = s.faces("<Z").edges(cq.selectors.BoxSelector(
        (b.CX - tp.WIN_W / 2 - 0.1, b.CY - tp.WIN_H / 2 - 0.1, Z_F - 0.1),
        (b.CX + tp.WIN_W / 2 + 0.1, b.CY + tp.WIN_H / 2 + 0.1, Z_F + 0.1))).chamfer(tp.WIN_CH)
    # pegs + standoffs (as the test plate)
    for x, y in b.hole_centers():
        s = s.union(_cyl(x, y, tp.STANDOFF_D, Z_F + FRONT_T - 0.01, b.Z_PCB_FRONT))
        s = s.union(_cyl(x, y, tp.PEG_D, b.Z_PCB_FRONT - 0.01, tp.PEG_PROUD))
    # screw bosses with pilots
    for x, y in BOSSES:
        s = s.union(_cyl(x, y, BOSS_D, Z_F + FRONT_T - 0.01, Z_SPLIT))
        s = s.cut(_cyl(x, y, PILOT_D, Z_F + SKIN, Z_SPLIT + 1))
    # notch in the bottom wall (and lip) for the shared cable channel; it sits inside the plinth slot
    s = s.cut(_box(CHAN_X0, CHAN_X1, OY0 - 1, IY0 + 0.5, CHAN_Z0, CHAN_Z1))
    return s


def back():
    # walls: inner part (inside the lip, with clearance) from z 0..LIP_H, full wall from LIP_H..Z_BO
    full = _rrect(OW, OH, Z_SPLIT + LIP_H, Z_BO, CORNER_R)
    full = full.faces(">Z").edges().chamfer(BED_CH)
    inset = LIP_T + LIP_CLR
    low = _rrect(OW - 2 * inset, OH - 2 * inset, Z_SPLIT, Z_SPLIT + LIP_H + 0.01, max(CORNER_R - inset, 0.3))
    s = full.union(low)
    s = s.cut(_rrect(OW - 2 * WALL, OH - 2 * WALL, Z_SPLIT - 1, Z_BI, CORNER_R - 1.0))
    # PCB clamp posts around the holes, relieved for the peg tips
    for x, y in b.hole_centers():
        s = s.union(_cyl(x, y, POST_D, Z_SPLIT + 0.0, Z_BI + 0.01))
        s = s.cut(_cyl(x, y, PEG_REL_D, Z_SPLIT - 0.1, tp.PEG_PROUD + 0.5))
    # screw posts down to the bezel bosses, clearance holes, recessed heads
    for x, y in BOSSES:
        s = s.union(_cyl(x, y, BOSS_D, Z_SPLIT, Z_BI + 0.01))
        s = s.cut(_cyl(x, y, CLEAR_D, Z_SPLIT - 0.1, Z_BO + 0.1))
        s = s.cut(_cyl(x, y, HEAD_D, HEAD_SEAT, Z_BO + 0.1))
    # BOOT/RST flexure tabs: U slot, hinge on the +y side, pinhole in the middle
    for y0, y1 in (b.BOOT_Y, b.RST_Y):
        cx, cy = sum(b.SW_X) / 2, (y0 + y1) / 2
        u = _box(cx - TAB_W / 2 - TAB_SLOT, cx + TAB_W / 2 + TAB_SLOT, cy - TAB_L / 2 - TAB_SLOT, cy + TAB_L / 2,
                 Z_BI - 0.1, Z_BO + 0.1).cut(
            _box(cx - TAB_W / 2, cx + TAB_W / 2, cy - TAB_L / 2, cy + TAB_L / 2 + 1, Z_BI - 1, Z_BO + 1))
        s = s.cut(u).cut(_cyl(cx, cy, PIN_D, Z_BI - 0.1, Z_BO + 0.1))
    # tongue under the slab, with the ribbon channel and two insert holes
    # 0.2 mm below the bezel's bottom wall; it joins the back cover only above the lap joint
    t = _box(TONGUE_X0, TONGUE_X1, TONGUE_Y0, TONGUE_Y1 - TONGUE_GAP, TONGUE_Z0, TONGUE_Z1)
    t = t.edges("|Y").fillet(1.0)
    t = t.union(_box(TONGUE_X0, TONGUE_X1, TONGUE_Y1 - TONGUE_GAP - 0.01, TONGUE_Y1 + 0.5, Z_SPLIT + LIP_H + 0.01,
                     TONGUE_Z1))
    s = s.union(t)
    s = s.cut(_box(CHAN_X0, CHAN_X1, TONGUE_Y0 - 1, IY0 + 0.5, CHAN_Z0, CHAN_Z1))
    if TONGUE_CHAN_OPEN:
        # open the channel through the tongue's front face, so the cables drop in sideways as the back cover goes
        # on (no plug has to thread through a closed tunnel); the plinth slot's front wall closes it again
        s = s.cut(_box(CHAN_X0, CHAN_X1, TONGUE_Y0 - 1, TONGUE_Y1, TONGUE_Z0 - 1, CHAN_Z0 + 0.01))
    for x in INSERT_X:
        s = s.cut(cq.Workplane(obj=cq.Solid.makeCylinder(INSERT_D / 2, INSERT_L + 0.01,
                                                         cq.Vector(x, TONGUE_Y0 - 0.01, INSERT_Z),
                                                         cq.Vector(0, 1, 0))))
        # screw-tip relief past the insert
        s = s.cut(cq.Workplane(obj=cq.Solid.makeCylinder(hw.TIP_RELIEF_D / 2, INSERT_L + hw.TIP_RELIEF_L,
                                                         cq.Vector(x, TONGUE_Y0 - 0.01, INSERT_Z),
                                                         cq.Vector(0, 1, 0))))
    return s


def ribbon_path():
    """Swept-envelope stand-in for the plug head + ribbon inside the slab, for clearance checks."""
    head = _box(-PLUG_L, -0.05, b.USB_Y - PLUG_W / 2, b.USB_Y + PLUG_W / 2, PLUG_ZC - PLUG_T / 2,
                PLUG_ZC + PLUG_T / 2)
    z0, z1 = RIB_Z0, RIB_Z0 + RIBBON_T
    sx = IX0 + 1.0 + RIBBON_W / 2                        # down the USB-side bay
    side = _box(sx - RIBBON_W / 2, sx + RIBBON_W / 2, IY0 + 1.0, b.USB_Y - PLUG_W / 2 + 0.01, z0, z1)
    by0 = IY0 + 1.0                                      # along the bottom bay, flat fold at each corner
    bay = _box(sx - RIBBON_W / 2, RIB_XC + RIBBON_W / 2, by0, by0 + RIBBON_W, z0, z1)
    drop = _box(RIB_XC - RIBBON_W / 2, RIB_XC + RIBBON_W / 2, TONGUE_Y0 - 0.5, by0 + 0.01, z0, z1)
    return head.union(side).union(bay).union(drop)


def p4_plug():
    """P4 plug envelope (on the PCB back face, sticking down past the bottom edge) plus the lead below it."""
    plug = _box(b.P4_X[0], b.P4_X[1], -b.P4_PLUG_L, 1.0, 0.05, b.P4_H)
    # lead leaves the plug's end, drops to just above the ribbon and slides into the channel
    x0 = min(b.P4_X[0] + 1.0, LEAD_CX - LEAD_W / 2)
    x1 = max(b.P4_X[1] - 1.0, LEAD_CX + LEAD_W / 2)
    bend = _box(x0, x1, IY0 + 0.5, -b.P4_PLUG_L + 0.01, LEAD_Z0, 2.5)
    drop = _box(LEAD_CX - LEAD_W / 2, LEAD_CX + LEAD_W / 2, TONGUE_Y0 - 0.5, IY0 + 0.51, LEAD_Z0, LEAD_Z1)
    return plug.union(bend).union(drop)


def build():
    return {"bezel": bezel(), "back": back()}
