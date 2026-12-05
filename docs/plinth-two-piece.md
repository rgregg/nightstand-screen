# Two-piece plinth

Status: prototype for Ryan's review (2026-12-03; fasteners and sensor guides updated 2026-12-04). Ryan chose the rear
panel-mount USB-C socket, and it is now the default. CAD is in `enclosure/plinth.py`; the checks are in
`enclosure/tests/` and run with `python enclosure.py --check`.

## Goal

The plinth is the base the slab (screen) stands in. It becomes two printed pieces that fit together, with every cable
and part inside. The old plinth was one solid block. Its ribbon and sensor-lead grooves and its sensor pocket were
open to the desk, and a small plate covered only the weight pocket.

## What goes in or through the plinth

| Item | Size (mm) | Where it enters and leaves | Source |
|---|---|---|---|
| USB-C cable from the board to the rear socket (default) | round, 4.5 OD; right-angle plug at the board | Comes down the tongue channel (13 × 4.6), then the plinth passage (13.6 × 12.4) to the floor. It runs back along a tunnel, with a slack bay for spare length, to the socket's overmold. | socket drawing below |
| Rear panel-mount USB-C socket (default) | flange 28 × 8.5 × ~3, overmold 13 wide, 40.5 deep | Flange in a slot behind the back wall; the opening is 37 mm right of centre (seen from the front) | Premier Cable drawing PCM-A-002 |
| USB-C power cable, flat (`REAR_EXIT = "cable"` only) | ribbon 9 × 1.2; plug head 8 × 12 × 6.5 | Same passage; back along a 10.6 × 3 tunnel and out the back face 39 mm right of centre | `slab.py` (placeholders until the cable arrives) |
| VEML7700 lead, P4 (GND / 3.3V / IO17 / IO18) | P4 plug about 7 × 8 × 4; lead about 4 × 2.2 | Shares the tongue channel and passage with the ribbon. On the floor it turns forward along a 5 × 3 band into the sensor pocket. | `board.py` (estimates) |
| VEML7700 breakout (Adafruit layout, Ryan's board) | 16.5 × 16.6 × 1.6 (thickness assumed) | Sensor pocket behind the front wall. A 4 mm window sits 1.5 mm right of centre, 11.3 mm above the desk. | `plinth.py`, see "Light sensor" |
| Steel ballast | main pocket 78.4 × 46 × 21, front-left pocket 12 × 24 × 9 (about 307 g of shot at 50 % packing) | Both closed by the base | `plinth.py` |
| Tongue screws | 2 × M3x12 button head (ISO 7380) into 2 M3 heat-set inserts (5 OD × 6) in the tongue | From below, through counterbores (reached with the base off) | `hardware.py` |
| Base screws | 6 × M3x10 button head (ISO 7380) + 6 M3 heat-set inserts (5 OD × 6) in the body | Up through flat counterbores in the base into the body | `hardware.py` |
| Feet | 4 × 10 mm stick-on bumpers | Recesses 1 mm deep in the base | moved |

The board, its USB-C plug and the P4 plug all stay inside the slab, as before.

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

Ryan's stock: M3 button-head screws (ISO 7380: head 5.7 across, 1.65 tall) and M3 heat-set inserts 5 mm across. Every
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
  x = 48.3) so the larger 4.6 insert holes keep 1.5 mm of wall from the cable tunnel.

### Tongue screw seats

These were already counterbored (6.5 across, along the screw axis, flat floor square to it), not countersunk, so
only the length changed. The bite into the tongue went from 5.5 to 7.0, so the screw runs through the whole 6 mm
insert. That leaves 4.8 mm of plastic under the head. The counterbore opens upward as the body prints, so it needs no
bridges.

The slab's back-cover screws (M3x10 into bezel pilots) already sit in 6.2 × 2.0 head pockets, which fit button heads.

## Rear exit (`REAR_EXIT`)

- `"port"` (default, Ryan's choice): a panel-mount USB-C socket at the back.
- `"cable"` (alternative): the continuous flat cable leaves through a 10 × 1.6 slot in the back rim. The slot is open
  to the underside, so the far plug never has to thread through it, and a tab on the base closes it under the cable.
  A strain-relief wave sits just inside it. Build it with `python enclosure.py --cable` (files get a `_cable` suffix).

### The socket

The pocket is sized to the eared USB-C socket overmold that Premier Cable makes and Adafruit sells on its panel-mount
cables 4053 (USB-C socket to USB-A plug) and 4056 (USB-C socket to Micro-B plug). Its drawing, PCM-A-002, is the only
published drawing I found for an eared USB-C socket:
<https://cdn-shop.adafruit.com/product-files/4053/4053_PCM-A-002_TYPE_C_F-USB_A_M_30cm_SCREW.pdf>.

| Dimension | Drawing | Model (`plinth.py`) |
|---|---|---|
| Flange (ear plate) | 28 × 8.5, M3 ears 20 mm apart | `PORT_FLANGE` 28 × 8.5 × 3.0 (thickness not on the drawing: estimate) |
| Overmold behind the flange | 13 wide, 40.5 from the flange face to the boot end | `PORT_BODY` 13 × 8.0 (height estimate) × 37.5 |
| Cable | OD 4.5 | `PORT_CABLE_D` 4.5 |
| Clearance | | 0.3 a side (`PORT_CLR`) |

How it mounts:
- The ears lie horizontal, and the flange drops into a slot just behind a 1.6 mm back wall, open to the underside.
  The wall holds it against a pull and the slot's back wall against a push; the rim and base hold it from below. The
  two supplied M3 screws are left out, so no screw heads show on the back.
- The opening in the back wall is a 12.8 × 7.2 stadium, not just the receptacle. A plug's overmold goes into it, so the
  plug mates fully whatever the wall thickness.
- The opening sits on the flat part of the back face, 7.25 mm above the desk. The centre is 37 mm right of centre:
  2 mm left of the passage line, so the 28 mm flange keeps 3.7 mm of side wall.
- The round cable leaves the overmold's front end and runs forward in a 4.5 mm-tall tunnel to the passage foot. A
  14.4 × 22 × 10 slack bay between them takes about 10 cm of spare length.

Buying it:
- The socket must be this eared molding with a USB-C male on the other end, and that male must be left/right-angled
  (it bends along the board edge, in the board's plane, not up or down). Adafruit sells this molding only with USB-A
  and Micro-B plugs. Search for "USB-C female screw panel mount to left/right angle USB-C male extension, 30 cm", and
  check the listing's flange against 28 × 8.5 with 20 mm ears before ordering. If the flange differs, change
  `PORT_FLANGE` / `PORT_BODY`.
- Shortest length that reaches: about 20 cm board to socket, so 30 cm leaves about 10 cm for the slack bay.
- Measure on arrival and update the model: flange thickness, overmold height, and the right-angle plug's size at the
  board.

Ruled out:
- Adafruit 4261, a round USB-C jack-to-jack adapter. Its 28 mm round flange and 20.5 mm thread don't fit a 30 mm back
  face with a 3.5 mm top fillet.
- Flat FPC USB-C extension kits (flat ribbon, 90° male, small screw-mounted socket board). They match the slab's
  flat-cable design best, but I found no listing with published socket-board dimensions.
- DataPro 1678-0006R (right-angle male, panel female with 4-40 nuts, USB 3.1). Its drawing needs an account.

## Light sensor

Ryan's board has the genuine Adafruit VEML7700 layout, with every part on the top side. Its outline (16.5 × 16.6) is
measured. The other numbers were scaled from his photo, and Ryan has taken them as final (2026-12-04), so no caliper
checks are pending. All of them are parameters in `plinth.py`.

| Feature | Value | Parameter |
|---|---|---|
| Outline W × H | 16.5 × 16.6 (measured) | `SENS_BOARD` |
| PCB thickness | 1.6 (standard) | `SENS_BOARD[2]` |
| Sensing element | 9.75 from the left edge, 8.3 up from the bottom (parts side facing you): 1.5 right of centre | `SENS_ELEM_DX`, `SENS_ELEM_DZ` |
| Sensor package | clear, about 6.8 × 2.4, upright at the board's centre | — |
| Tallest top-side part | about 1.5 (regulator, sensor) | `SENS_PART_H` |
| Nearest top-side parts to the side edges | capacitors 1.3 in from the left edge, resistor network 2.7 in from the right; mounting-hole pads run nearly to the edges | `SENS_PARTS_IN` |
| Header | 5 holes at 2.54 pitch (VIN, 3Vo, GND, SCL, SDA), centred, about 2.2 above the bottom edge | `SENS_HEADER_Z` |
| Mounting holes | 2 × about 2.5 dia, top corners, centres about 2.5 in from the top and side edges (not used) | `SENS_HOLES` |

How it fits:
- The board slides up into side guides (0.3 mm clearance), parts side facing the window, header edge down. Its
  bottom edge rests on the base, and there is 0.5 mm over its top edge.
- The guides grip only the PCB's edges and its bare back face. Behind the board they overlap 1.5 mm. In front, on the
  parts side, they overlap only 0.8 mm (`SENS_LIP`), which clears the left-edge capacitors (1.3 in) by 0.5 and the
  resistor network (2.7 in) by 1.9. The lip can touch the outer rim of the mounting-hole pads in the top corners, which
  is harmless: they are bare pads made to take a screw head.
- The front wall is 1.8 mm from the board face (tallest part + 0.3).
- The window is 4 mm across, centred on the sensing element (1.5 right of the board centre, 11.3 above the desk). A
  1 mm error in the element's position still leaves it inside the window with 0.5 mm to spare. The check for light
  from the screen leaking in to the sensor still passes.
- The lead arrives along the floor band at the bottom of the pocket, level with the header row, and the wires have
  about 8 mm behind the board to bend.
- The top-corner holes are not used. Pins or screws through them would run front to back, across the slide-in
  direction, and no screwdriver reaches into the 12 mm-deep pocket. The guides and the base already hold the board
  to ±0.3 mm.

## Slab change

The tongue's channel was a closed 13 × 4.6 tunnel, so the far end of the cable (a plug or socket) could not get
through it. It is now open on the tongue's front face (`slab.TONGUE_CHAN_OPEN`): the cables drop in as the back cover
goes on, and the plinth slot's front wall closes the channel again. The plinth passage is the tongue's full thickness
(13.6 × 12.4), so a USB-C plug or socket body fits through. A USB-A plug (about 16 wide) does not.

## Assembly order

1. Lay the ribbon and lead in the slab and close the back cover. The cables drop into the open tongue channel.
2. Feed the cable ends down the plinth passage and set the tongue in the slot.
3. Press the heat-set inserts (two in the tongue, six in the body) flush. With the body upside down, drive the two
   M3x12 button-head tongue screws.
4. Drop the socket's flange into its slot, coil the spare cable in the slack bay, and lay the rest in the tunnel (or,
   in cable mode, lay the ribbon in its tunnel and out the rear slot).
5. Solder the lead to the VEML7700's header holes (3.3V to VIN, GND, IO17 to SCL, IO18 to SDA; 3Vo unused). Slide the
   board into its guides, parts side to the window and header edge down.
6. Fill the weight pocket.
7. Screw on the base with the 6 × M3x10 button-head screws (the four side lugs drop into their notches in the rim),
   then stick on the feet.

## Checks (all in `enclosure/tests/`, 45 pass)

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
- The four walls are solid from the desk up to 20 mm, except the sensor window and the rear exit, in both modes.
- The tongue covers the passage, and the passage passes a USB-C plug head.
- The sensor board is captured on all sides with 0.3 mm clearance. On the parts side the guides overlap at most
  0.8 mm and leave the capacitor and resistor-network zones clear over the board's full height. Behind it they overlap
  1.5 mm. The window is centred on the sensing element and
  covers it within ±1 mm. The tallest parts clear the front wall, and there is room behind the board for the wires.
- Socket: the flange is captured both ways, the opening is on the flat back face, the side wall is at least 2.5 mm,
  the round cable's path is clear, and the slack bay is big enough.
- Cable mode: the strain-relief teeth overlap the cable path and still leave room for the ribbon, and the flat
  cable's path is clear.
- Both ballast pockets have solid roofs and clear the tongue-screw counterbores.
- Both printed pieces sit flat on the bed and fit a 220 × 220 bed.

Kept and updated: the sensor window is light-tight, the tip check, and the feet check.

## Tip-over margin

The design must not tip backward over the rear feet under a 2 N tap at the screen centre (74.6 mm up). To widen the
margin without changing the outside:
- The main ballast pocket grew to the side wall (x0 −47 → −50.4) and rearward (y1 42 → 44).
- A front-left pocket was added under the slot, which moves mass forward, away from the pivot.

| | Before | Bigger pockets | Now (4 mm base) |
|---|---|---|---|
| Total mass (with ballast at 50 % packing) | 436 g | 464 g | 451 g |
| Ballast | 272 g | 307 g | 292 g |
| Centre of mass (Y) | 15.7 mm | 15.8 mm | 15.6 mm |
| Restoring moment about the rear feet | 155 N·mm | 165 N·mm | 161 N·mm |
| Tap moment (2 N) | 149 N·mm | 149 N·mm | 149 N·mm |
| Largest tap it survives | 2.08 N | 2.21 N | 2.16 N |

The 4 mm base raises every pocket floor by 1 mm, which costs about 15 g of ballast.

Packing the ballast denser (lead shot, or steel at about 60 %) is the cheapest further gain.

## Assumptions

- Any FDM printer with a 220 × 220 bed or larger. The parts are 108 × 93 × 30 (body) and 104.7 × 86.6 × 4 (base).
- M3 heat-set inserts 5.0 OD × 6.0 long, everywhere (`hardware.py`; correct them there after measuring).
- M3 button-head screws (ISO 7380), M3x10 for the base and M3x12 for the tongue. 0.2 mm layers, for the bridges.
- The VEML7700 lead is soldered straight into the header holes, with no header pins. The board's sizes are in
  "Light sensor" above (final).
- The ballast fills its pocket to 50 %. The tip-over check passes, 161 N·mm against 149 N·mm needed for a 2 N tap,
  but the margin is thin.
- The socket's flange thickness (3.0) and overmold height (8.0) are estimates; the rest is from the drawing.
- The round 4.5 mm socket cable fits the slab's tongue channel (4.6) and side bay, but the slab is still modelled for
  the flat cable. Check the right-angle plug's overmold against the 11 mm side bay when the cable arrives.

## Open questions for Ryan

- Socket cable: buy one whose flange matches 28 × 8.5 with 20 mm ears, and whose male end is left/right-angled.
- The socket sits 37 mm right of centre (2 mm in from the 39 mm Ryan approved) so its flange clears the side wall.
- The slot floor prints as a 20° tilted bridge (as before). Check that the tongue seats fully on a test print.
- Real sizes of the flat cable and the P4 plug.
- Socket flange thickness (3.0) and overmold height (8.0) are estimates until the cable arrives. Measure them and
  update `PORT_FLANGE` / `PORT_BODY`.
- Insert size: confirm 5.0 OD × 6.0 long with calipers and correct `hardware.py` if it differs.
