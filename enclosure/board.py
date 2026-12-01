"""Sunton ESP32-8048S043C board geometry, measured by Ryan with calipers (2026-11-30).

Board frame: seen from the BACK (component side), USB-C short edge on the left.
x runs along the 123.25 mm edge (x = 0 at the USB-C edge), y along the 74.0 mm edge (y = 0 at the bottom).
z = 0 is the PCB back face; the PCB front is z = -PCB_T and the display (and the viewer) are toward -z.
"""

PCB_W, PCB_H, PCB_T = 123.25, 74.0, 1.6

# Mounting holes: centres 116.2 x 66.8 mm apart (thermostat case STEP), centred on the PCB (~3.5 mm from edges).
HOLE_DX, HOLE_DY, HOLE_D = 116.2, 66.8, 3.2

# USB-C receptacle on the x = 0 edge, measured to its edges: 29.5 from the top, 36.15 from the bottom.
USB_W = 8.35
USB_Y = 36.15 + USB_W / 2           # 40.325 from the bottom edge

# BOOT / RST tactile switches on the back, 4.5 mm in from the x = PCB_W edge, 3.5 x 6.0 mm, 4.5 mm tall.
SW_X = (PCB_W - 4.5 - 3.5, PCB_W - 4.5)   # 115.25 .. 118.75
BOOT_Y = (17.0, 23.0)
RST_Y = (27.25, 33.25)
SW_H = 4.5

# P4 (sensor I2C: GND / 3.3V / IO17 / IO18) on the bottom edge, its near side 12.5 mm from the USB-C edge.
# Connector width and plug length are estimates (JST-GH/PicoBlade-class 4-pin) until measured.
P4_X0 = 12.5
P4_W, P4_PLUG_L, P4_H = 7.0, 8.0, 4.0
P4_X = (P4_X0, P4_X0 + P4_W)

# Display module: centred on the hole pattern. DISP_T = PCB front face to glass face, until measured.
DISP_W, DISP_H = 105.5, 67.2
DISP_T = 4.0

# Lit (active) area of a 4.3" 800x480 panel; its margins inside the module are not measured yet.
LIT_W, LIT_H = 95.0, 53.9

TILT = 20.0

CX, CY = PCB_W / 2, PCB_H / 2
Z_PCB_FRONT = -PCB_T
Z_GLASS = -PCB_T - DISP_T


def hole_centers():
    return [(CX + sx * HOLE_DX / 2, CY + sy * HOLE_DY / 2) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def display_rect():
    return (CX, CY, DISP_W, DISP_H)


def lit_rect(dx=0.0, dy=0.0):
    return (CX + dx, CY + dy, LIT_W, LIT_H)
