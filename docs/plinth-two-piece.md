# Two-piece plinth

Status: prototype (2026-12-03; fasteners and sensor guides updated 2026-12-04; board mirrored,
deeper bezel and light lip after the slab test fit, 2026-12-05; DIY USB-C receptacle and plug, 2026-12-06; sensor entry through the rim, 2026-12-08; power through P1 and an open
bezel notch after the dry fit, 2026-12-08; rounder slab, 2026-12-08; P1 position from a photo and cable test fit, 2026-12-08; bezel opening sized to the measured black border, 2026-12-09). The owner chose the rear
panel-mount USB-C socket, and it is now the default. CAD is in `enclosure/plinth.py`; the checks are in
`enclosure/tests/` and run with `python enclosure.py --check`.

A voice variant (ReSpeaker Lite and a speaker, 2.6 mm taller) is in [voice-plinth.md](voice-plinth.md).

## Goal

The plinth is the base the slab (screen) stands in. It becomes two printed pieces that fit together, with every cable
and part inside. The old plinth was one solid block. Its ribbon and sensor-lead grooves and its sensor pocket were
open to the desk, and a small plate covered only the weight pocket.

## What goes in or through the plinth

| Item | Size (mm) | Where it enters and leaves | Source |
|---|---|---|---|
| Power wires from the rear socket to the board's P1 header (default) | 2 × about 26 AWG silicone (VBUS → P1 5V, GND → P1 GND), or the 1.25 mm 4-pin cable's own wires; 1.25 mm 4-pin plug at P1 | From P1 along the slab's bays, then down the tongue channel (13 × 4.6), then the plinth passage (13.6 × 12.4) to the floor. It runs back along a tunnel, with a slack bay for spare length, to the receptacle pocket. | "The socket and cable" |
| Rear panel USB-C receptacle (default) | plate 20.1 × 6.7 × 1.5; module behind it about 10.5 × 4.5 × 13 | Plate flush in a recess in the back face, 37 mm left of centre (seen from the front), held by 2 × M2 × 8 self-tapping screws | listing and photo, see "The socket and cable" |
| USB-C power cable, flat (`REAR_EXIT = "cable"` only) | ribbon 9 × 1.2; plug head 8 × 12 × 6.5 | Same passage; back along a 10.6 × 3 tunnel and out the back face 39 mm left of centre | `slab.py` (placeholders until the cable arrives) |
| VEML7700 lead, P4 (GND / 3.3V / IO17 / IO18) | 4-pin pigtail, its plug in P4 (smaller than P1, likely JST-SH 1.0 mm; modelled as 7 × 8 × 4), wires soldered to the module's pads; lead about 4 × 2.2 | Shares the tongue channel and passage with the ribbon. On the floor it turns forward along a 5 × 3 band into the sensor pocket. | `board.py` (estimates) |
| VEML7700 module (small generic board) | 16.5 × 16.6 × 1.6 (thickness assumed) | Sensor pocket behind the front wall. The cover over it (slots by default) is centred 1.5 mm right of centre, 11.3 mm above the desk. | `plinth.py`, see "Light sensor" |
| Steel ballast | main pocket 78.4 × 46 × 21, front-right pocket 12 × 24 × 9 (about 307 g of shot at 50 % packing) | Both closed by the base | `plinth.py` |
| Tongue screws | 2 × M3x12 button head (ISO 7380) into 2 M3 heat-set inserts (5 OD × 6) in the tongue | From below, through counterbores (reached with the base off) | `hardware.py` |
| Base screws | 6 × M3x10 button head (ISO 7380) + 6 M3 heat-set inserts (5 OD × 6) in the body | Up through flat counterbores in the base into the body | `hardware.py` |
| Feet | 4 × 10 mm stick-on bumpers | Recesses 1 mm deep in the base | moved |

The board, the P1 and P4 plugs and their leads all stay inside the slab. The board's own USB-C stays empty.

## Options considered

**A. Body and base, split at the underside (chosen).** The body is the whole visible block: top, four walls, the
tongue slot, and every mount and channel. A flat base fills a rebate inside a 3 mm rim, flush with it, and 6
M3 button-head screws go into heat-set inserts. The rebate locates the base, so it needs no dowels.
- Seam: only on the underside.
- Printing: the body prints top-down. Every cavity opens upward and needs no support, and the top gets the bed
  finish. The base prints flat.
- Mounting: everything mounts in the body, and the base holds it in place from below. The sensor slides into guides,
  the socket is captured in a pocket, and the ballast is closed in.
- Service: take the base off and every cable, the sensor, the ballast and both tongue screws are in reach.
- Strain relief: an out-of-plane wave. One tooth hangs from the tunnel roof and two teeth come up from the base, so the
  flat cable is pinched when the base goes on.
- Cost: the counterbored tongue screws are now inside, so the base must come off before the slab can.

**B. Vertical clamshell (left and right halves at X = 0).** Each half carries half of each channel, and the cables are
laid in before the halves close. Dowels and cross screws join them.
- Seam: across the top, front and back, right under the screen, the worst place for it to show.
- Fit: the tongue slot is split down its length, so its fit depends on how well the halves align.
- Printing: each half prints on its cut face. The angled slot and the sensor window then sit on vertical faces, so
  the slot floor needs support.
- Rejected on appearance and slot accuracy.

**C. Inner chassis and outer sleeve.** A chassis tray carries the slot block, the mounts, the channels and the
ballast. It slides up into a five-sided sleeve and is screwed from below.
- Seam: on the underside, as in A, and the outside is a single clean shell.
- Space: the walls are doubled in a 30 mm-tall plinth, which takes about 4 mm of every cavity.
- Fit: the tongue has to pass through two parts with their tolerances stacked.
- Weakness: the sleeve's top is thin where the slot cuts through it.
- Printing: more filament and time.
- It does nothing that A doesn't, so A wins.

## Fasteners

Fasteners used: M3 button-head screws (ISO 7380: head 5.7 across, 1.65 tall) and M3 heat-set inserts 5 mm across. Every
insert and screw size is in `enclosure/hardware.py`. Measure an insert with calipers and correct `INSERT_OD` /
`INSERT_LEN` there; every insert hole follows.

| | Assumed | Hole in the model |
|---|---|---|
| Heat-set insert, M3 | 5.0 OD × 6.0 long | 4.6 × 6.5 deep, then a 3.2 × 2.5 screw-tip relief; at least 1.5 mm of plastic round it |
| Button-head seat | head 5.7 × 1.65 | 6.2 counterbore, 2.0 deep (the head sits 0.35 below the surface), flat floor |

### Parts list

| Qty | Part | Where | Why this length |
|---|---|---|---|
| 6 | M3 × 10 button head (ISO 7380) | base → body | 2.0 of base under the head, then the whole 6 mm insert, then 2.0 into the tip relief, which ends 1.0 further on. The screw can't bottom out. |
| 6 | M3 heat-set insert, 5 OD × 6 | body, base screws | pressed flush with the rebate ceiling |
| 2 | M3 × 12 button head (ISO 7380) | plinth → tongue | 5.0 from the counterbore floor to the tongue (4.8 of plastic plus the 0.2 slot gap), then the whole insert and 1.0 more. The tip stays at least 1.8 short of the relief's end, whether the tongue sits on the slot floor or 0.2 above it. |
| 2 | M3 heat-set insert, 5 OD × 6 | tongue | pressed flush with the tongue's bottom face |
| 4 | 10 mm stick-on bumper | base | 1 mm recesses |

M3 × 8 would leave the base screws' tips exactly at the end of the insert, which is cutting it fine. Don't go longer
than M3 × 10: an M3 × 12 would bottom out in the relief.

### Base screw seats

- The base is now 4 mm thick (it was 3), so a 2 mm counterbore still leaves 2 mm of plastic under each head.
- The base prints on its underside, so each counterbore's roof is an overhang. Two stacked bridge layers (0.2 mm
  each, set by `hardware.BRIDGE_LAYER`) make it print without supports. The first layer leaves a slot as wide as the
  clearance hole across the counterbore, the second a square, and the round 3.4 hole carries on above that. Print at
  0.2 mm layers so they land on whole layers.
- The four side screws sit too close to the rebate's edge for a 6.2 counterbore. The base grows a small round lug
  round each one (6.2 bore, 1.0 wall), and the rim has a matching notch with the usual 0.2 gap. Both are on the
  underside only, and the rim keeps at least 1.4 mm of wall outside each notch. The right-hand pair moved 0.1 mm outward (to
  x = 48.3 on the tunnel's side) so the larger 4.6 insert holes keep 1.5 mm of wall from the cable tunnel.

### Tongue screw seats

These were already counterbored (6.5 across, along the screw axis, flat floor square to it), not countersunk, so
only the length changed. The bite into the tongue went from 5.5 to 7.0, so the screw runs through the whole 6 mm
insert. That leaves 4.8 mm of plastic under the head. The counterbore opens upward as the body prints, so it needs no
bridges.

The slab's back-cover screws (M3x10 into bezel pilots) already sit in 6.2 × 2.0 head pockets, which fit button heads.

## Rear exit (`REAR_EXIT`)

- `"port"` (default): a panel-mount USB-C socket at the back.
- `"cable"` (alternative): the continuous flat cable leaves through a 10 × 1.6 slot in the back rim. The slot is open
  to the underside, so the far plug never has to thread through it, and a tab on the base closes it under the cable.
  A strain-relief wave sits just inside it. Build it with `python enclosure.py --cable` (files get a `_cable` suffix).
  Its board end assumed a molded USB-C plug in the board's own USB-C, which doesn't fit the side bay (see "Board end:
  power through P1"), so only its plinth side still applies.

### The socket and cable (2026-12-06)

The cable is soldered by hand from two bare parts, so no bought cable assembly is needed. The sizes come from the
listings; the ones read off the photos are caliper checks.

**Rear panel receptacle** (`plinth.py`, `PORT_*`): a flat mounting plate with two 2 mm through-holes, the USB-C
receptacle in an oval rim on its face, and a small solder PCB behind it.

| Dimension | Source | Model | Check with calipers |
|---|---|---|---|
| Plate | 20.1 × 6.7 × 1.5 (listing) | `PORT_PLATE` | thickness, to set the recess depth |
| Hole centres | ~15.3 (photo) | `PORT_HOLE_DX` | yes |
| Holes | 2 mm, through (listing) | M2 screws | |
| Receptacle and solder PCB behind the plate | ~10.5 wide × 4.5 tall × 13 long (photo) | `PORT_MODULE` | yes, all three |
| Rim proud of the plate | looks flush (photo) | not modelled | yes |

How it mounts:
- The plate sits flush in a recess in the back face, 0.2 mm all round. Its centre is 7.8 mm above the desk and 37 mm
  left of centre, seen from the front.
- The receptacle and its solder PCB push in from outside through a 10.9 × 4.9 opening in the wall. Behind the wall
  there is a pocket, open to the rebate, with 6 mm for the wires to bend behind the pads. The pocket then meets the
  tunnel and slack bay.
- Two M2 × 8 screws (pan or button head) go through the plate into 1.6 mm self-tapping pilot holes, which end 1 mm
  past the screw tips. That is 6.5 mm of thread in plastic. The heads are on the plate, so the socket comes off from
  outside. M2 inserts would fit too, but the build uses M3, and M3 is too big for the plate's 2 mm holes.
- Assembly: solder the wires to the receptacle, feed them in through the opening from outside, then press the plate
  into its recess and drive the two screws.

**Board end: power through P1** (2026-12-08). At the dry fit the bare solder-on USB-C male at the board's USB-C
(it stuck 9.4 mm out into the 11.3 mm side bay) didn't fit once its wires were soldered on. The board is now powered
through its 4-pin `P1` header instead (silkscreened 5V and GND; the other two pins are TX/RX), 1.25 mm pitch, which
The 1.25 mm 4-pin cables used here fit:

- Rear receptacle VBUS → P1 5V, GND → P1 GND, with about 26 AWG silicone or the 1.25 mm cable's own wires. Leave
  TX/RX unconnected. Go by the silkscreen for the pin order: published pinouts disagree on it.
- **CC resistors:** with nothing on the receptacle's CC pins, a USB-C charger on a C-to-C cable gives no 5 V. Unless
  the receptacle's little PCB already has them, solder a 5.1 kΩ resistor from each of CC1 and CC2 to GND at the
  receptacle (or power it from a USB-A charger with an A-to-C cable, which is always on).
- The board's own USB-C stays empty. Day-to-day updates are OTA. To flash over USB, take the back cover off and lift
  the board out of the bezel (a cable plug won't clear the bezel's side wall with the board seated), and unplug the
  rear supply first so the two 5 V sources aren't tied together.
- **Where P1 is** (from a photo of the back, 2026-12-08, scaled off the mounting holes): a side-entry header on
  the back face at the **USB-C edge, below the receptacle**, its mouth at the board edge, so the plug goes in parallel
  to the board from the right (seen from the back). The housing spans 17.0 to 27.9 mm up from the bottom edge
  (centre 22.4, `board.P1_POS`) and reaches 5.3 mm onto the board. Pins, top to bottom: GND, RXD, TXD, 5V. The plug
  sits in the USB-side bay (11.3 wide). The model takes it as 7.5 wide, its end 9.0 past the board edge, 4.0 tall (the
  back plate is 5.0 above the PCB); a real MX1.25 plug ends about 3 to 4 mm out, so the wires have about 7 mm to turn
  down. From there the lead runs down the 4.5 mm lane between the board's edge and the bottom corner boss (the plug is
  15 mm or more above that boss and clear of the R12 corner), then along the bottom bay into the shared channel.
  **The test fit (2026-12-08): the P1 cable fits in the printed slab and routes down through the cable notch with
  no change to the parts.**
- The check of the measured spot is backed by the earlier sweep: the plug and its lead are checked at every spot P1
  could physically take on the bottom edge and both short edges (10.5 mm clear of each corner's mounting hole, and
  clear of the USB-C receptacle), and nothing touches either slab part. That is why all four screw bosses moved into
  the cavity's corners (the lower pair were inboard on the bottom bay, the upper pair 5.5 in from the side walls), and
  for the R12 slab corners 4 mm off the corners: the top pair inward along the top wall, the bottom pair up the side
  bays (see "Slab change").
- The side bays keep their 11 mm, so the slab outline is unchanged. The USB-side bay holds the P1 plug.

**Wire:** two power wires (or the 1.25 mm 4-pin lead's) run flat from P1 along the bays into the shared channel,
under the sensor lead, then down the tongue channel (13 × 4.6). In the plinth the tunnel is sized for a 3 mm bundle
(`PORT_CABLE_D`), and the slack bay (14.4 × 43 × 10) takes any spare length. The plinth did not change for this.

## Light sensor

The sensor is a small generic VEML7700 module, not the Adafruit STEMMA QT board, with every part on the top
side. Its outline (16.5 × 16.6) is measured. Its lead is a 4-pin pigtail: the plug goes into P4 on the board (a
smaller plug than P1, likely JST-SH 1.0 mm) and the wires are soldered to the module's VIN, GND, SCL and SDA pads. The other numbers were scaled from a photo and taken as final (2026-12-04), so no caliper
checks are pending. All of them are parameters in `plinth.py`.

| Feature | Value | Parameter |
|---|---|---|
| Outline W × H | 16.5 × 16.6 (measured) | `SENS_BOARD` |
| PCB thickness | 1.6 (standard) | `SENS_BOARD[2]` |
| Sensing element | 9.75 from the left edge, 8.3 up from the bottom (parts side facing you): 1.5 right of centre | `SENS_ELEM_DX`, `SENS_ELEM_DZ` |
| Sensor package | clear, about 6.8 × 2.4, upright at the board's centre | — |
| Tallest top-side part | the sensor chip, 2.4 above the PCB (measured at the plinth test fit; the photo estimate was 1.5) | `SENS_PART_H` |
| Nearest top-side parts to the side edges | capacitors 1.3 in from the left edge, resistor network 2.7 in from the right; mounting-hole pads run nearly to the edges | `SENS_PARTS_IN` |
| Solder pads | VIN, GND, SCL, SDA at 2.54 pitch, centred, about 2.2 above the bottom edge | `SENS_HEADER_Z` |
| Mounting holes | 2 × about 2.5 dia, top corners, centres about 2.5 in from the top and side edges (not used) | `SENS_HOLES` |

How it fits:
- The board slides up into side guides (0.3 mm clearance), parts side facing the window, header edge down. Its
  bottom edge rests on the base, and there is 0.5 mm over its top edge.
- The guides grip only the PCB's edges and its bare back face. Behind the board they overlap 1.5 mm. In front, on the
  parts side, they overlap only 0.8 mm (`SENS_LIP`), which clears the left-edge capacitors (1.3 in) by 0.5 and the
  resistor network (2.7 in) by 1.9. The lip can touch the outer rim of the mounting-hole pads in the top corners, which
  is harmless: they are bare pads made to take a screw head.
- The front wall is 3.0 mm from the board face (the 2.4 mm chip + the 0.3 guide clearance + 0.3), so the chip still
  clears the wall by 0.3 with the board pushed forward in its guides. It was 1.8 at first, which stopped the board
  going in at the test fit, then 2.8 (4adab06).
- The board goes in from below, with the base off, and the chip side has to pass the base rim. The front wall is 1.6
  thick but the rim is 3.0, so on the 4adab06 print the rim's inner edge overhung the parts room by 1.4 mm and the
  chip hit it ("it can't get over the lip of the base", 2026-12-08). The rim is now notched between the front
  guide lips (14.9 wide, from the front wall's inner face back to the rebate edge, the full 4 mm rim height), and the
  base has a matching tab (0.2 mm gap) that closes it, flush with the underside. A check sweeps the board, plus the
  chip height over the whole parts zone, plus 0.25 mm a side, from below the underside to its seat; nothing touches.
- The cover over the sensor is centred on the sensing element (1.5 right of the board centre, 11.3 above the desk).
  See "Sensor cover" below. The check for light from the screen leaking in to the sensor still passes.
- The lead arrives along the floor band at the bottom of the pocket, level with the header row, and the wires have
  about 8 mm behind the board to bend.
- The top-corner holes are not used. Pins or screws through them would run front to back, across the slide-in
  direction, and no screwdriver reaches into the 12 mm-deep pocket. The guides and the base already hold the board
  to ±0.3 mm.

### Sensor cover (2026-12-06)

The board should not be visible through an open hole. `plinth.SENS_COVER` picks one of three covers; only the
plinth body changes. The default export writes the slots as `nightstand_plinth.stl` and the others as
`nightstand_plinth_sensor-skin.stl` and `nightstand_plinth_sensor-open.stl` (`--sensor=skin|open` builds just one).
`plinth_sensor_covers.png` and `plinth_sensor_covers_section.png` show them side by side.

| Cover | What it is | Filament | Open area vs the old Ø4 window (12.6 mm²) |
|---|---|---|---|
| `slots` (default) | 4 vertical slots, 0.7 wide × 5 tall, 0.9 ribs (5.5 × 5 overall), through the 1.6 wall, each angled 28° in plan so no straight-on line passes through: the board can't be seen from in front | any colour | 14.0 mm² in the face (111 %). Along the slot angle the clear aperture is 0.62 × 5 per slot, 12.4 mm² (98 %); straight on it is 0 |
| `skin` | a closed 0.5 mm skin on the face over a Ø6 recess from inside; the chip sits about 1.5 mm behind it | light/white/natural PETG only: a dark colour blocks the light | none: light diffuses through the plastic |
| `open` | the old Ø4 open window | any | 100 % |

- The slots are angled so the opening on the front face shifts 0.85 mm sideways by the inner face. Light from in
  front and to the left (as you face the clock) goes straight through; light from straight ahead or the right
  reaches the chip after one bounce off the slot walls. In print the wall is vertical, the slots are vertical, and
  their 0.7 mm-wide ends are short bridges: no supports.
- The skin prints as one or two perimeters on a vertical wall. Turn on the slicer's thin-wall detection (PrusaSlicer
  "detect thin walls", Orca/Bambu "detect thin wall") so it isn't dropped.
- Either cover lowers the lux the firmware reads compared with the open window (the skin by much more, and it varies
  with colour and thickness). The auto-brightness thresholds may need a calibration factor: read the lux with the
  cover on in a room at a known level (or next to a phone light meter) and scale.

## Slab test fit (2026-12-05)

The bezel and back cover were printed from 9127af0. The PCB fitted and was well supported, but:

- **The glass stood 1.5 mm proud of the bezel face all round.** The display module is 5.5 mm from the PCB front to
  the glass, not the 4.0 assumed (`board.DISP_T`). The bezel is now deeper, with standoffs 1.5 mm taller.
- **The USB-C and BOOT/RST were on the wrong sides, with P4 on the bottom edge.** So the board model was mirrored, not
  rotated. Seen from the back, the USB-C is on the right, BOOT/RST on the left, and P4 on the bottom edge 12.5 mm from
  the USB-C end (`board.py`). Everything keyed to them is mirrored: the switch tabs, the USB-C plug and ribbon bay,
  and the shared channel through the bezel and tongue. In the plinth (`plinth.SIDE`, now −1) the passage, rear
  socket, tunnel, slack bay, both ballast pockets and the base screws are mirrored. The socket is now 37 mm left of
  centre seen from the front. The sensor window stays put, because it is keyed to the sensor board.
- **Light leak round the screen edge**: the glass now sits against a 0.8 mm lip
  (`slab.GLASS_LIP_T`) that overlaps the module's inactive border by 1.2 mm all round (`GLASS_LIP_W`). The glass
  is 0.8 mm behind the bezel face, no longer flush. The opening is 103.1 × 64.8, still at least 3 mm clear of the
  95 × 53.9 lit area each side. [Superseded 2026-12-09: the opening now hides the black border, see "Slab change".]
  Behind the lip the module sits in a close-fit pocket, 0.2 mm a side
  (`GLASS_CLR`). Light from the backlight's edge would have to turn round the glass's front edge, and the lip covers
  it. No foam tape is needed. If a glow still shows at a corner, a strip of black electrical tape on the lip's back
  face fixes it.
- The slab is now placed by its back-bottom edge (`plinth.SLAB_BACK`). The tongue, slot and plinth interior stay where
  they were, and the 2.3 mm thicker slab grows forward. Its front-bottom edge is now 2.2 mm below the plinth top
  (it was 3).

## Slab change

**Bezel opening hides the black border (2026-12-09).** With the screen on, the black (unlit) border on
the glass was measured, as the screen stands on the nightstand: top 4.0, left 5.0, right 5.0, bottom 8.5 (the ribbon edge). The
old 103.1 × 64.8 opening left 3-7 mm of it showing. In the board frame the bottom is y = 0, the P4 edge toward the
plinth and tongue, not the mirrored x axis (`board.DISP_BORDER`).
- Lit area 95.5 × 54.7 (`board.LIT_W`, `LIT_H`), centred left/right and 2.25 mm above the glass centre
  (`LIT_DX`, `LIT_DY`; `board.lit_rect()`).
- The opening is the lit area plus 0.5 mm a side (`slab.OPEN_MARGIN`), 96.5 × 55.7, moved up with it
  (`OPEN_CX`, `OPEN_CY`). The lip now covers the glass by 4.5 at each side, 3.5 at the top and 8.0 at the bottom;
  at most 0.5 mm of black border shows on any side.
- Opening corners R0.9 at the glass (`OPEN_R`, was R3): with a 0.5 margin, R3 would have clipped the lit corners by
  0.4. R0.9 leaves them 0.33 clear.
- A 45-degree bevel, 0.6 deep, on the opening's front edge (`OPEN_BEVEL`, replacing the 0.3 edge break), leaving a
  0.2 mm land at the glass. Seen at an angle, the wider lip no longer shades the picture's edge. As printed front
  down it is a 45-degree overhang, so no supports. At the bezel face the opening is 97.7 × 56.9 with about R1.5 corners.
- The glass pocket, lip thickness and everything else are unchanged; only the bezel STL changes.

**Rounder slab (2026-12-08).** The slab should look more designed. Of three rendered options, C was picked:
- Plan corners R12 (were R2.5; `slab.CORNER_R`). With the bosses where they were, R8 was the limit; moved 4 mm
  (`slab.BOSS_SHIFT`), they allow about R13.5 before a back-cover screw-head pocket has under 1.2 mm of wall (1.8 at
  R12). The top pair moved inward along the top wall (still 0.5 clear of the board's top corners, and above the
  highest P1 spot on a short edge); the bottom pair moved up the side bays (below the lowest P1 spot, keeping the
  lane beside the board). The cavity's own corner radius stops at 8 (`INNER_R_MAX`), so the wall thickens into the
  corner instead of crowding a P1 plug at the top of a short edge.
- A 3 mm round-over on the bezel's front perimeter edge and 1 mm on the back cover's back edge (`FRONT_R`, `BACK_R`).
  Both edges print on the bed, so below the point where the round passes 45 degrees it becomes a 45-degree chamfer
  tangent to it (`slab._soft_edge`): no overhang past 45 degrees and no supports, and that foot replaces the 0.6 mm
  elephant's-foot chamfer. The 3 mm front round echoes the plinth's 3.5 mm top-edge round, so the plinth is unchanged.
- A 0.5 mm chamfer on each side of the lap joint's outer edge (`SEAM_CH`): the bezel/back seam reads as a deliberate
  V reveal instead of a hairline. Both chamfers face up as printed.
- The glass opening's corners are R3 (`OPEN_R`, was 0.3). The pocket behind the lip stays square for the module;
  the lit area is still clear. [R0.9 since 2026-12-09, with the smaller opening.]
- The slab-to-plinth joint is unchanged: the rounded bottom edge leaves under 0.1 mm of gap at the slot mouth.

**Open bezel notch (2026-12-08).** The shared channel leaves the slab through a notch in the bezel's bottom wall.
The notch stopped 0.8 mm short of the top of the lap-joint lip, so a 1.2 × 0.8 mm strip of lip ran across it and
closed it into a small box the wires had to be threaded through ("a very thin line", the dry fit). The notch now
runs out through the lip (`slab.BEZEL_NOTCH_OPEN`), so with the board in the bezel the wires lay in from the back.
When the back cover goes on, its wall fills the gap from behind, so the slab stays closed there. The notch sits
inside the plinth slot, out of sight.

**Open tongue channel.**

The tongue's channel was a closed 13 × 4.6 tunnel, so the far end of the cable (a plug or socket) could not get
through it. It is now open on the tongue's front face (`slab.TONGUE_CHAN_OPEN`): the cables drop in as the back cover
goes on, and the plinth slot's front wall closes the channel again. The plinth passage is the tongue's full thickness
(13.6 × 12.4), so a USB-C plug or socket body fits through. A USB-A plug (about 16 wide) does not.

## Assembly order

1. Plug the power lead into P1 (from the right, seen from the back: the header is on the USB-C edge, below the
   receptacle) and the sensor pigtail into P4. Run the power lead down the USB-side bay in the lane between the board
   and the corner boss, then lay both flat along the bottom bay and drop them into the bezel's open notch. Close the back cover. The cables drop into the open tongue channel.
2. Feed the cable ends down the plinth passage and set the tongue in the slot.
3. Press the heat-set inserts (two in the tongue, six in the body) flush. With the body upside down, drive the two
   M3x12 button-head tongue screws.
4. Feed the receptacle's wires in through the back-wall opening from outside, press its plate into the recess and
   drive the two M2 × 8 screws. Coil the spare wire in the slack bay and lay the rest in the tunnel (or, in cable
   mode, lay the ribbon in its tunnel and out the rear slot).
5. Solder the pigtail's wires to the VEML7700 module's pads (3.3V to VIN, GND, IO17 to SCL, IO18 to SDA). Slide the
   board into its guides, parts side to the window and header edge down.
6. Fill the weight pocket.
7. Screw on the base with the 6 × M3x10 button-head screws (the four side lugs drop into their notches in the rim),
   then stick on the feet.

## Checks (all in `enclosure/tests/`, 61 pass)

New checks:
- The base sits flush in the rebate with 0.2 mm clearance.
- Base screws: the button head fits its counterbore and sits below the underside, with at least 2 mm of base under
  it. The stacked bridge layers are in place, and each counterbore keeps at least 1 mm of base round it (the side
  lugs), with at least 1.2 mm of rim outside each lug.
- Every insert hole (base and tongue) is 4.6 × 6.5 for a 5 × 6 insert, with a tip relief beyond it and at least
  1.5 mm of plastic round both, in both rear-exit modes.
- Screw lengths: the base M3x10 and the tongue M3x12 each run through the whole insert and stop at least 0.5 mm short
  of the end of the tip relief. The tongue check holds with the tongue on the slot floor or lifted by the slot gap.
  The tongue counterbore takes a button head with at least 2 mm of plastic under it.
- The underside is closed except at the screw holes, in both rear-exit modes.
- The four walls are solid from the desk up to 20 mm, except the sensor cover's openings and the rear exit, in both modes.
- The tongue covers the passage, and the passage passes a USB-C plug head.
- Glass seat: the 5.5 mm module fits with no overlap, the lip overlaps its border by at least 1.2 mm on every side,
  the glass bears on the lip, the pocket is 0.2 mm a side, and the PCB lands on the standoffs.
- Bezel opening (2026-12-09): the lit area is the glass less the measured border, with the 8.5 mm side at the
  bottom (the P4 / plinth edge). The opening clears the lit area by at least 0.3 on each side, at every depth through
  the lip, and the lit corners by at least 0.3; the lip overlaps the glass by at least 3 mm on every side and leaves
  at most 0.5 mm of border showing. The 45-degree front bevel is open at the face and leaves a land at the glass.
- Mirrored layout: USB-C on the right (seen from the back), switches on the left, P4 and the channel at the USB-C
  end; the P1 plug and lead and the P4 plug clear both slab parts; the plinth's passage, socket and tunnel are on the
  channel's side and the ballast on the other.
- The sensor board is captured on all sides with 0.3 mm clearance. On the parts side the guides overlap at most
  0.8 mm and leave the capacitor and resistor-network zones clear over the board's full height. Behind it they overlap
  1.5 mm. The tallest parts (the 2.4 mm chip) clear the front wall by at least 0.3 with the board pushed forward, and
  there is room behind the board for the wires.
- The sensor board goes in: the board and the chip-height parts zone, grown 0.25 mm a side, slide straight up from
  below the underside to the seat without touching the body (both rear-exit modes), the seated board clears the base,
  and the base's tab fills the rim notch.
- Sensor cover, for each of slots, skin and open: it covers the sensing element within ±1 mm and stays inside the
  pocket's front lips. Slots: 3 to 5 slots, 0.6 to 0.8 wide with 0.8 to 1.0 ribs; every slot is open over its height
  with closed ends and ribs between, and no straight-on line passes through the wall anywhere across the grille.
  Skin: 0.4 to 0.6 thick, recessed behind, with the chip close behind it. The default is slots.
- Socket: the plate sits flush in its recess with a floor behind it, the module passes through into a pocket with
  bend room, it's on the flat back face above the base, and the side wall is at least 2.5 mm. The M2 pilots sit
  inside the plate and clear the module with at least 1 mm of plastic, and they're blind 1 mm past the screw tips.
  The wire path is clear, and the slack bay is big enough.
- P1 at its measured spot (USB-C edge, centre 22.4 up, below the receptacle): the header housing clears the back
  cover, the plug leaves 2 mm or more to the side wall for the wires to turn, sits 15 mm or more above the bottom
  corner boss and off the rounded corners, and its lead clears both slab parts and the P4 lead on its way down the
  lane by the board to the channel.
- P1 power (2026-12-08): the P1 plug and its lead clear both slab parts at every spot P1 could take on the bottom
  edge and both short edges, and the plug clears the back plate by 1 mm. The top screw bosses sit wholly above the
  highest P1 spot on a short edge and clear the board's corners; the bottom pair sit below the lowest P1 spot and
  4.5 mm or more from the board's side edges. The board's USB-C has no plug modelled.
- Rounder slab (2026-12-08): plan corners at least R10, every boss inside the outline with at least 1 mm of skin,
  every screw-head pocket with at least 1.2 mm of wall, also just under the rounded back edge. The front and back
  rounds have their 45-degree feet on the bed face and the seam has its V reveal on both parts.
- The bezel's channel notch is open through the lip, the lip is whole either side of it, and the back cover closes
  the gap from behind.
- Cable mode: the strain-relief teeth overlap the cable path and still leave room for the ribbon, and the flat
  cable's path is clear.
- Both ballast pockets have solid roofs and clear the tongue-screw counterbores.
- Both printed pieces sit flat on the bed and fit a 220 × 220 bed.

Kept and updated: the sensor window is light-tight, the tip check, and the feet check.

## Tip-over margin

The design must not tip backward over the rear feet under a 2 N tap at the screen centre (75.5 mm up; it was 74.6 before the bezel got deeper). To widen the
margin without changing the outside:
- The main ballast pocket grew to the side wall (x0 −47 → −50.4) and rearward (y1 42 → 44).
- A front pocket was added under the slot (now front-right, on the side away from the passage), which moves mass forward, away from the pivot.

| | Before | Bigger pockets | 4 mm base | Now (deeper bezel) |
|---|---|---|---|---|
| Total mass (with ballast at 50 % packing) | 436 g | 464 g | 451 g | 453 g |
| Ballast | 272 g | 307 g | 292 g | 292 g |
| Centre of mass (Y) | 15.7 mm | 15.8 mm | 15.6 mm | 15.5 mm |
| Restoring moment about the rear feet | 155 N·mm | 165 N·mm | 161 N·mm | 162 N·mm |
| Tap moment (2 N) | 149 N·mm | 149 N·mm | 149 N·mm | 151 N·mm |
| Largest tap it survives | 2.08 N | 2.21 N | 2.16 N | 2.15 N |

The 4 mm base raises every pocket floor by 1 mm, which costs about 15 g of ballast.

Packing the ballast denser (lead shot, or steel at about 60 %) is the cheapest further gain.

## Assumptions

- Any FDM printer with a 220 × 220 bed or larger. The parts are 108 × 93 × 30 (body) and 104.7 × 88.0 × 4 (base, with its sensor tab).
- M3 heat-set inserts 5.0 OD × 6.0 long, everywhere (`hardware.py`; correct them there after measuring).
- M3 button-head screws (ISO 7380), M3x10 for the base and M3x12 for the tongue. 0.2 mm layers, for the bridges.
- The VEML7700 lead is a 4-pin pigtail from P4, soldered straight to the module's pads. The board's sizes are in
  "Light sensor" above (final).
- The ballast fills its pocket to 50 %. The tip-over check passes, 162 N·mm against 151 N·mm needed for a 2 N tap,
  but the margin is thin.
- The receptacle's hole spacing and module size, and the plug's thickness, are read off listing photos (see "The
  socket and cable").

## Open questions

- The socket sits 37 mm left of centre (2 mm in from the passage line). It moved to the left with the mirrored board
  (2026-12-05).
- The slot floor prints as a 20° tilted bridge (as before). Check that the tongue seats fully on a test print.
- Real size of the P4 plug (likely JST-SH 1.0 mm). (The P1 plug, modelled 7.5 × 9.0 past the edge × 4.0, fits: test fit 2026-12-08.)
- Does the panel receptacle's PCB have the two 5.1 kΩ CC resistors? If not, add them (see "The socket and cable").
- Receptacle, with calipers: plate thickness (1.5), hole centres (15.3), and the module behind the plate (10.5 wide ×
  4.5 tall × 13 long). Update `PORT_PLATE`, `PORT_HOLE_DX` and `PORT_MODULE`.
- Insert size: confirm 5.0 OD × 6.0 long with calipers and correct `hardware.py` if it differs.
