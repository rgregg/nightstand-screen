"""Render the voice plinth's images (docs/voice/img) from its STLs: the print files for the body and base, and the
stand-ins (boards, speaker, plug, foam, screws, inserts) that `python enclosure.py --voice` writes next to them.

Shaded pyvista renders with feature edges; section views are capped (closed meshes clipped by a plane); numbered
callouts are projected from 3D points and drawn onto a copy of the parts-diagram renders.

    cd enclosure
    python enclosure.py --voice                   # STLs + stand-ins into enclosure/out/voice/
    pip install pyvista pillow                    # on top of requirements.txt
    python render_voice.py                        # or: render_voice.py [STL_DIR] [OUT_DIR]

Callout numbers match the keys in docs/voice-plinth.md: keep CALLOUTS below in step with it.
"""
import math
import os
import sys

import numpy as np
import pyvista as pv
import vtk
from PIL import Image, ImageDraw, ImageFont

import hardware as hw
import plinth as pl
import plinth_voice as v
import respeaker as rs

pv.OFF_SCREEN = True
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "out", "voice")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(REPO, "docs", "voice", "img")
RAW = os.path.join(SRC, "raw")                     # un-annotated renders (not committed)
os.makedirs(OUT, exist_ok=True)
os.makedirs(RAW, exist_ok=True)
W, H = 1600, 1100

BLACK = "#3a3d42"; BODY = "#8a8f96"; BASE = "#6f8fae"; BRASS = "#d4a63a"; STEEL = "#c9ced4"; PCB = "#2f7d4f"
RSPK = "#1f2328"; FOAM = "#e07b39"; PLUG = "#30343a"; WHITE = "#f0f0f0"; RED = "#c1121f"; XIAO = "#3b6fb6"
SENSOR = "#2f8f5f"; PORT = "#9a9a9a"

STAND = {  # stand-in file -> colour
    "board_pcb": PCB, "board_mic0": STEEL, "board_mic1": STEEL, "board_mute": WHITE, "board_usr": WHITE,
    "board_led": "#ffffff", "board_usb": STEEL, "board_jack": "#222222", "board_spk_conn": WHITE,
    "board_xmos_parts": "#1c1c1c", "board_xiao": XIAO, "board_xiao_usb": STEEL,
    "spk_speaker": RSPK, "spk_cone": "#555a60", "plug": PLUG, "foam_mic": FOAM, "foam_spk": FOAM, "board_screws": STEEL,
    "sensor": SENSOR, "port": PORT, "inserts": BRASS, "base_screws": STEEL,
}


def load(name):
    return pv.read(os.path.join(SRC, name))


def body_mesh():
    """The body's print STL back in the desk frame (it prints top down: (x, y, z) -> (x, -y, P_H - z))."""
    m = load(v.PRINT_NAMES["plinth"] + ".stl")
    q = m.points.copy()
    m.points = np.c_[q[:, 0], -q[:, 1], v.P_H - q[:, 2]]          # a rotation (180 about X): normals stay outward
    return m


def base_mesh():
    return load(v.PRINT_NAMES["base"] + ".stl")


def stand(name):
    return load(os.path.join("standins", name + ".stl"))


def new():
    p = pv.Plotter(off_screen=True, window_size=(W, H), lighting="none")
    p.set_background("white")
    p.add_light(pv.Light(light_type="headlight", intensity=0.55))
    p.add_light(pv.Light(position=(1, 1, 2), focal_point=(0, 0, 0), light_type="camera light", intensity=0.55))
    p.add_light(pv.Light(position=(-1, 0.4, 0.6), focal_point=(0, 0, 0), light_type="camera light", intensity=0.25))
    return p


def part(p, m, color, edges=True, opacity=1.0):
    p.add_mesh(m, color=color, smooth_shading=False, specular=0.25, specular_power=20, ambient=0.18, diffuse=0.8,
               opacity=opacity)
    if edges:
        fe = m.extract_feature_edges(feature_angle=35, boundary_edges=False, non_manifold_edges=False,
                                     manifold_edges=False)
        if fe.n_points:
            p.add_mesh(fe, color="#15171a", line_width=1.4)


def clip(m, normal, origin):
    """Keep the side of the plane the normal points to, capped (closed meshes)."""
    try:
        c = m.clip_closed_surface(normal=normal, origin=origin)
        if c.n_points:
            return c
    except Exception:
        pass
    return m.clip(normal=[-n for n in normal], origin=origin)


def finish(p, name, pts, cam, title=None):
    p.camera_position = cam["pos"]
    if "zoom" in cam:
        p.camera.zoom(cam["zoom"])
    if cam.get("parallel"):
        p.enable_parallel_projection()
        p.camera.parallel_scale = cam["parallel"]
    try:
        p.enable_anti_aliasing("ssaa")
    except Exception:
        pass
    if title:
        p.add_text(title, position="upper_left", font_size=13, color="#202124")
    p.render()
    out = {}
    for k, xyz in pts.items():
        c = vtk.vtkCoordinate()
        c.SetCoordinateSystemToWorld()
        c.SetValue(*map(float, xyz))
        d = c.GetComputedDoubleDisplayValue(p.renderer)
        out[k] = [round(d[0], 1), round(H - d[1], 1)]
    p.screenshot(os.path.join(RAW, f"{name}.png"))
    p.close()
    return out


def add_standins(p, names, xform=None):
    for n in names:
        m = stand(n)
        if xform:
            m = xform(m)
        part(p, m, STAND[n], edges=not n.startswith("foam"))


BOARD = ["board_pcb", "board_mic0", "board_mic1", "board_mute", "board_usr", "board_led", "board_usb", "board_jack",
         "board_spk_conn", "board_xmos_parts", "board_xiao", "board_xiao_usb"]
res = {}

# ---------------- outside: assembled, front 3/4 and back 3/4 ----------------
for name, cam in (
        ("outside_front", {"pos": [(-210, -330, 190), (0, 10, 45), (0, 0, 1)], "zoom": 1.05}),
        ("outside_back", {"pos": [(230, 300, 230), (0, 10, 30), (0, 0, 1)], "zoom": 1.15})):
    p = new()
    part(p, stand("bezel"), BLACK)
    part(p, stand("back"), "#55595f")
    part(p, body_mesh(), BODY)
    part(p, base_mesh(), BASE)
    res[name] = finish(p, name, {}, cam)

# ---------------- top view of the plinth's top (slab hidden): the openings ----------------
p = new()
part(p, body_mesh(), BODY)
part(p, base_mesh(), BASE)
mx, my = v.mic_xy()[0], v.mic_xy()[1]
P = {"mic_r": (*v.mic_xy()[0], v.P_H), "mic_l": (*v.mic_xy()[1], v.P_H), "led": (*v.led_xy(), v.P_H),
     "mute": (*v.at(rs.BTN_MUTE), v.P_H), "xport": (54, v.BOARD_Y, v.xiao_usb_mouth()[2]),
     "rear": (pl.PORT_X, pl.P_D1, pl.PORT_ZC), "slot": (0, -10, v.P_H), "sens": (pl.SENS_WIN_X, pl.P_D0, pl.SENS_WIN_Z)}
res["top"] = finish(p, "top", P, {"pos": [(160, 190, 260), (0, 12, 10), (0, 0, 1)], "zoom": 1.25})

# ---------------- fit check 1: cut-away (the top off, and the front-left corner, down to the sensor pocket) -------
def cutaway_mesh():
    """The body cut with exact booleans in CadQuery (capped faces), written next to the stand-ins."""
    import cadquery as cq
    path = os.path.join(RAW, "body_cutaway.stl")
    with v.voice():
        b = v.body()
        b = b.cut(pl._box(-60, 60, v.CAV_Y0, 60, v.Z_CEIL - 0.6, 40))          # the top, behind the slot
        b = b.cut(pl._box(-60, 60, -60, v.CAV_Y0 + 0.01, pl.SENS_Z1 - 4.0, 40))   # in front: down into the pocket
        b = b.cut(pl._box(-60, 60, pl.P_D0 - 1, pl.SENS_Y0 + 4.0, pl.BASE_T + 6.0, 40))  # the front wall's top
    cq.exporters.export(b, path, tolerance=0.05, angularTolerance=0.1)
    return pv.read(path)


p = new()
part(p, cutaway_mesh(), BODY)
part(p, base_mesh(), BASE)
add_standins(p, BOARD + ["spk_speaker", "plug", "foam_mic", "board_screws", "sensor", "port"])
xiao_h, xmos_h = v.screw_holes()
P = {"board": (*v.at((12, -12)), v.Z_MIC_FACE), "led": (*v.led_xy(), v.Z_MIC_FACE + 1.0),
     "plug": (v.board_usb_mouth()[0] - 10, v.board_usb_mouth()[1], v.board_usb_mouth()[2] + 3.2),
     "mic": (*v.mic_xy()[1], v.Z_MIC_FACE + 1.0), "mic2": (*v.mic_xy()[0], v.Z_MIC_FACE + 1.0),
     "sens": (0, pl.SENS_Y0 + pl.SENS_GAP, 18), "spk": (v.SPK_X - 12, v.SPK_Y - rs.SPK[1] / 2, 21.0),
     "stand": (*xmos_h[0], v.Z_MIC_FACE + 1.0), "stand2": (*xiao_h[1], v.Z_MIC_FACE + 1.0),
     "bar": (v.SPK_X - 10, 41, v.Z_SPK_TOP + 3)}
res["fit_top"] = finish(p, "fit_top", P, {"pos": [(-170, -190, 230), (0, 12, 12), (0, 0, 1)], "zoom": 1.25})

# ---------------- fit check 1b: x-ray from the back (body ghosted) ----------------
p = new()
part(p, body_mesh(), BODY, edges=False, opacity=0.22)
part(p, base_mesh(), BASE)
add_standins(p, BOARD + ["spk_speaker", "plug", "foam_mic", "board_screws", "sensor", "port"])
P = {"xiao_usb": v.xiao_usb_mouth(), "xport": (pl.P_W / 2, v.BOARD_Y, v.xiao_usb_mouth()[2] + 4.25),
     "rear": (pl.PORT_X, pl.P_D1, pl.PORT_ZC), "plug": (v.board_usb_mouth()[0] - 10, v.board_usb_mouth()[1] + 6.2,
                                                       v.board_usb_mouth()[2]),
     "spk": (v.SPK_X + 15, v.SPK_Y + 24.8, 12), "xiao": (*v.at((-30, 8.9)), v.Z_PCB_F - 4),
     "sens": (0, pl.SENS_Y0 + pl.SENS_GAP + 1.6, 18)}
res["fit_xray"] = finish(p, "fit_xray", P, {"pos": [(170, 260, 190), (0, 10, 12), (0, 0, 1)], "zoom": 1.3})

# ---------------- fit check 2: section through the speaker, sensor and board, seen from the right ----------------
xs = v.SPK_X
p = new()
keep = lambda m: clip(m, (-1, 0, 0), (xs, 0, 0))         # keep x < xs, seen from +x
part(p, keep(body_mesh()), BODY)
part(p, keep(base_mesh()), BASE)
part(p, keep(stand("back")), "#55595f")
part(p, keep(stand("bezel")), BLACK)
for n in BOARD + ["spk_speaker", "spk_cone", "foam_mic", "foam_spk", "sensor", "plug"]:
    m = stand(n)
    b = m.bounds
    if b[0] < xs:
        part(p, keep(m) if b[1] > xs else m, STAND[n], edges=not n.startswith("foam"))
P = {"spk": (xs, v.SPK_Y + 10, 14), "grille": (xs, v.SPK_Y - 8, 0.8), "board": (xs, 30, v.Z_MIC_FACE - 0.8),
     "sens": (xs, pl.SENS_Y0 + 4, 15), "slot": (xs, -10, 25)}
res["fit_section"] = finish(p, "fit_section", P,
                            {"pos": [(320, 5, 40), (0, 5, 30), (0, 0, 1)], "parallel": 62})

# ---------------- parts diagram 1: the body upside down (as it's assembled), parts lifted out above it ----------
def flip(m, dz=0.0):
    """Desk frame -> the body's upside-down frame (its print orientation), lifted dz."""
    m = m.copy()
    q = m.points.copy()
    m.points = np.c_[q[:, 0], -q[:, 1], v.P_H - q[:, 2] + dz]
    return m


def fpt(x, y, z, dz=0.0):
    return (x, -y, v.P_H - z + dz)


xiao_h, xmos_h = v.screw_holes()
CAM_IN = {"pos": [(140, 190, 330), (0, -12, 20), (0, 0, 1)], "zoom": 1.25}
BODY_STL = load(v.PRINT_NAMES["plinth"] + ".stl")

# step A: the empty body, inserts above their holes
p = new()
part(p, BODY_STL, BODY)
part(p, flip(stand("inserts"), 12.0), BRASS)
P = {"ins": fpt(48.2, -27, pl.BASE_T, 12), "ins2": fpt(-48.3, 2, pl.BASE_T, 12), "ins3": fpt(*v.BASE_SCREWS[6], pl.BASE_T, 12),
     "ins4": fpt(-8, -14, pl.BASE_T, 12),
     "stand": fpt(*xiao_h[0], v.Z_MIC_FACE), "stand2": fpt(*xiao_h[1], v.Z_MIC_FACE),
     "pin": fpt(*xmos_h[0], v.Z_MIC_FACE - v.PIN_L), "pin2": fpt(*xmos_h[1], v.Z_MIC_FACE - v.PIN_L),
     "collar": fpt(*v.led_xy(), v.Z_MIC_FACE + 0.3), "mcollar": fpt(*v.mic_xy()[0], v.Z_CEIL - v.COLLAR_H),
     "mcollar2": fpt(*v.mic_xy()[1], v.Z_CEIL - v.COLLAR_H), "bar": fpt(v.SPK_X + 10, 41, v.Z_SPK_TOP),
     "xport": fpt(v.CAV_X, v.BOARD_Y, v.xiao_usb_mouth()[2]), "slack": fpt(-37, 20, pl.BASE_T + 1),
     "btn": fpt(*v.at(rs.BTN_USR), v.Z_CEIL)}
res["step_a"] = finish(p, "step_a", P, {"pos": [(-150, 170, 330), (0, -12, 20), (0, 0, 1)], "zoom": 1.25})

# step B: the board (foam rings on its mics, plug in its USB-C) goes in mic side down; two M2 x 4 screws
p = new()
part(p, BODY_STL, BODY)
part(p, flip(stand("inserts")), BRASS)
for n in BOARD:
    part(p, flip(stand(n), 30.0), STAND[n])
part(p, flip(stand("plug"), 30.0), PLUG)
part(p, flip(stand("foam_mic"), 15.0), FOAM, edges=False)
part(p, flip(stand("board_screws"), 52.0), STEEL)
P = {"foam": fpt(*v.mic_xy()[1], v.Z_MIC_FACE, 15), "foam2": fpt(*v.mic_xy()[0], v.Z_MIC_FACE, 15),
     "board": fpt(*v.at((8, 10)), v.Z_PCB_F, 30), "xiao": fpt(*v.at((-30, 0)), v.Z_PCB_F - 4, 30),
     "m2": fpt(*xiao_h[0], v.Z_PCB_F - 1.3, 52), "m2b": fpt(*xiao_h[1], v.Z_PCB_F - 1.3, 52),
     "plug": fpt(v.board_usb_mouth()[0] - 9, v.board_usb_mouth()[1], v.board_usb_mouth()[2] - 3.2, 30),
     "conn": fpt(*v.at((36.4, 0)), v.Z_PCB_F - rs.SPK_CONN[2], 30)}
res["step_b"] = finish(p, "step_b", P, CAM_IN)

# step C: the speaker goes in cone up (in this upside-down view), lead plugged into the board; gasket on its face
p = new()
part(p, BODY_STL, BODY)
part(p, flip(stand("inserts")), BRASS)
for n in BOARD + ["plug", "board_screws"]:
    part(p, flip(stand(n)), STAND[n])
part(p, flip(stand("spk_speaker"), 40.0), RSPK)
part(p, flip(stand("spk_cone"), 40.0), "#555a60")
part(p, flip(stand("foam_spk"), 62.0), FOAM, edges=False)
P = {"spk": fpt(v.SPK_X + rs.SPK[0] / 2, v.SPK_Y, 14, 40), "gasket": fpt(v.SPK_X + rs.SPK[0] / 2, v.SPK_Y + 10,
                                                                          v.SPK_FLOOR, 62),
     "ear": fpt(v.SPK_X, v.SPK_Y - rs.SPK_EAR_PITCH / 2 + 3.0, v.Z_CONE + 5, 40),
     "conn": fpt(*v.at((36.4, 0)), v.Z_PCB_F - rs.SPK_CONN[2])}
res["step_c"] = finish(p, "step_c", P, CAM_IN)

# ---------------- parts diagram 2: the base from above, with the speaker's gasket and the screws under it ----------
p = new()
part(p, base_mesh(), BASE)
EXD = 18
bs = stand("base_screws").translate((0, 0, -EXD), inplace=False)
part(p, bs, STEEL)
w, h_, _ = rs.SPK
gasket = pv.Box(bounds=(v.SPK_X - w / 2, v.SPK_X + w / 2, v.SPK_Y - h_ / 2, v.SPK_Y + h_ / 2, 12, 13.5))
hole = pv.Cylinder(center=(v.SPK_X, v.SPK_Y, 12.75), direction=(0, 0, 1), radius=rs.SPK_CONE_D / 2 + 0.5, height=3,
                   resolution=64)
gasket = gasket.triangulate().boolean_difference(hole.triangulate())
part(p, gasket, FOAM, edges=False)
for x, y in pl.FEET:
    part(p, pv.Cylinder(center=(x, y, -EXD - 10), direction=(0, 0, 1), radius=5, height=v.FEET_H, resolution=48),
         "#1d1f22")
gx = v.grille_xy()
P = {"bscr": (48.2, 48, -EXD + 0.5), "bscr2": (48.2, -27, -EXD + 0.5),
     "gasket": (v.SPK_X + w / 2, v.SPK_Y, 13.5), "grille": (v.SPK_X, v.SPK_Y + 10, v.SPK_FLOOR),
     "post": (*v.post_xy(), v.Z_PCB_F), "feet": (38, -24, -EXD - 10 - v.FEET_H / 2),
     "feet2": (-38, -24, -EXD - 10 - v.FEET_H / 2), "recess": (v.SPK_X - w / 2 - 0.4, v.SPK_Y - 20, pl.BASE_T),
     "tab": (0, -33.5, pl.BASE_T)}
res["parts_base"] = finish(p, "parts_base", P, {"pos": [(170, -200, 230), (0, 10, 0), (0, 0, 1)], "zoom": 1.25})

# ---------------- annotated images ----------------
# (render, [(point id, label offset, starts a new number)]): an entry that doesn't start a new number repeats the last.
# Numbers follow the keys in docs/voice-plinth.md.
CALLOUTS = [
    ("top", "voice_top", [("mic_r", (40, -40), 1), ("mic_l", (-40, -40), 0), ("led", (0, -55), 1),
                          ("mute", (45, -30), 1), ("xport", (50, 20), 1), ("rear", (-40, 40), 1)]),
    ("step_a", "voice_step_a", [("ins", (40, 30), 1), ("ins2", (-40, -30), 0), ("ins3", (-40, 30), 0),
                                ("ins4", (40, 30), 0), ("stand", (40, -35), 1), ("stand2", (40, -35), 0),
                                ("pin", (-40, -35), 1), ("pin2", (-40, -35), 0), ("mcollar", (40, 35), 1),
                                ("mcollar2", (-40, 35), 0), ("collar", (25, -45), 1), ("btn", (45, 25), 1),
                                ("bar", (-25, 45), 1), ("xport", (45, -10), 1)]),
    ("step_b", "voice_step_b", [("foam", (-45, 25), 1), ("foam2", (45, 25), 0), ("board", (45, -35), 1),
                                ("xiao", (45, 25), 1), ("m2", (45, -20), 1), ("m2b", (45, -20), 0),
                                ("plug", (-45, -25), 1), ("conn", (-35, 40), 1)]),
    ("step_c", "voice_step_c", [("spk", (-50, 20), 1), ("ear", (45, 20), 1), ("gasket", (45, -20), 1),
                                ("conn", (60, 25), 1)]),
    ("parts_base", "voice_parts_base", [("bscr", (45, 20), 1), ("bscr2", (45, 20), 0),
                                        ("recess", (-50, -20), 1), ("gasket", (50, -20), 1), ("grille", (40, 40), 1),
                                        ("post", (-40, -40), 1), ("feet", (45, 20), 1), ("feet2", (-45, 20), 0)]),
    ("fit_top", "voice_fit_top", [("board", (45, 25), 1), ("mic", (-30, -45), 1), ("mic2", (30, -45), 0),
                                  ("led", (10, -55), 1), ("stand", (-45, 10), 1), ("stand2", (35, -40), 0),
                                  ("plug", (-45, -35), 1), ("spk", (-45, 30), 1), ("bar", (-50, -20), 1),
                                  ("sens", (-45, 30), 1)]),
    ("fit_xray", "voice_fit_xray", [("xiao", (-40, 40), 1), ("xiao_usb", (-45, -40), 0), ("xport", (45, -20), 1),
                                    ("rear", (-35, 40), 1), ("plug", (-45, -30), 1), ("spk", (40, 40), 1),
                                    ("sens", (-45, -25), 1)]),
    ("fit_section", "voice_fit_section", [("spk", (40, -20), 1), ("grille", (40, 30), 1), ("board", (40, -35), 1),
                                          ("sens", (-40, -30), 1), ("slot", (-40, -40), 1)]),
]
RED_RGB = (193, 18, 31)
FONT = ImageFont.truetype(os.path.join(REPO, "assets", "roboto_medium.ttf"), 28)


def annotate(src, dst, marks, pts):
    im = Image.open(os.path.join(RAW, src + ".png")).convert("RGB")
    d = ImageDraw.Draw(im)
    num = 0
    anchors = [pts[pid] for pid, _, _ in marks]
    labels = [[x + ox * 1.6, y + oy * 1.6] for (x, y), (_, (ox, oy), _) in zip(anchors, marks)]
    W, H = im.size
    for _ in range(300):                       # push labels off each other and off every anchor
        moved = False
        for i, li in enumerate(labels):
            for j, q in enumerate(labels + anchors):
                if j == i:
                    continue
                need = 58.0 if j < len(labels) else 34.0
                dx, dy = li[0] - q[0], li[1] - q[1]
                dist = math.hypot(dx, dy)
                if dist < need:
                    if dist < 1e-6:
                        dx, dy, dist = 1.0, 0.3, 1.04
                    k = (need - dist) / dist * (0.5 if j < len(labels) else 1.0)
                    li[0] += dx * k
                    li[1] += dy * k
                    moved = True
            li[0] = min(max(li[0], 30), W - 30)
            li[1] = min(max(li[1], 30), H - 30)
        if not moved:
            break
    for (pid, _, new_num), (x, y), (lx, ly) in zip(marks, anchors, labels):
        num += new_num
        d.line([(x, y), (lx, ly)], fill=RED_RGB, width=3)
        d.ellipse([x - 6, y - 6, x + 6, y + 6], fill=RED_RGB)
        d.ellipse([lx - 25, ly - 25, lx + 25, ly + 25], fill=RED_RGB)
        d.text((lx, ly), str(num), fill="white", font=FONT, anchor="mm")
    im.save(os.path.join(OUT, dst + ".png"), optimize=True)


for src, dst, marks in CALLOUTS:
    annotate(src, dst, marks, res[src])
for name in ("outside_front", "outside_back"):
    Image.open(os.path.join(RAW, name + ".png")).convert("RGB").save(os.path.join(OUT, f"voice_{name}.png"),
                                                                    optimize=True)
print("wrote", OUT)
