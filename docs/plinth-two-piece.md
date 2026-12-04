# Two-piece plinth

Status: prototype for Ryan's review (2026-12-03). CAD is in `enclosure/plinth.py`; the checks are in
`enclosure/tests/` and run with `python enclosure.py --check`.

## Goal

The plinth is the base the slab (screen) stands in. It becomes two printed pieces that fit together, with every cable
and part inside. The old plinth was one solid block. Its ribbon and sensor-lead grooves and its sensor pocket were
open to the desk, and a small plate covered only the weight pocket.

## What goes in or through the plinth

| Item | Size (mm) | Where it enters and leaves | Source |
|---|---|---|---|
| USB-C power cable, flat, right-angle plug at the board | ribbon 9 × 1.2; plug head 8 × 12 × 6.5 | Comes down the tongue channel (13 × 4.6), then the plinth passage (13.6 × 12.4) to the floor. It runs back along a tunnel (10.6 × 3) and leaves the back face 39 mm right of centre (seen from the front). | `slab.py` (placeholders until the cable arrives) |
| VEML7700 lead, P4 (GND / 3.3V / IO17 / IO18) | P4 plug about 7 × 8 × 4; lead about 4 × 2.2 | Shares the tongue channel and passage with the ribbon. On the floor it turns forward along a 5 × 3 band into the sensor pocket. | `board.py` (estimates) |
| VEML7700 breakout (Adafruit 4162 size) | 25.4 × 17.8 × 1.6 | Sensor pocket behind the front wall. A 3 mm window sits 11.9 mm above the desk. | `plinth.py` |
| Steel ballast | pocket 75 × 44 × 21 (about 270 g of shot at 50 % packing) | Weight pocket, closed by the base | `plinth.py` |
| Tongue screws | 2 × M3x12 into the tongue's heat-set inserts | From below, through counterbores (reached with the base off) | unchanged |
| Base screws | 6 × M3x8 countersunk (ISO 10642) + 6 M3 heat-set inserts (hole 4.0 × 6) | Up through the base into the body | new |
| Feet | 4 × 10 mm stick-on bumpers | Recesses 1 mm deep in the base | moved |
| Panel-mount USB-C socket (only in `REAR_EXIT = "port"`) | body about 12.5 × 6.5 × 16; receptacle 8.94 × 3.26 | Pocket at the back wall, face flush with it | placeholder |

The board, its USB-C plug and the P4 plug all stay inside the slab, as before.

## Options considered

**A. Body and base, split at the underside (chosen).** The body is the whole visible block: top, four walls, the
tongue slot, and every mount and channel. A flat base fills a rebate inside a 3 mm rim, flush with it, and 6
countersunk M3 screws go into heat-set inserts. The rebate locates the base, so it needs no dowels.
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

## Rear exit (`REAR_EXIT`)

- `"cable"` (default; the hardware the slab is already drawn for): the continuous flat cable leaves through a 10 ×
  1.6 slot in the back rim. The slot is open to the underside, so the far plug never has to thread through it, and a
  tab on the base closes it under the cable. The strain-relief wave is just inside it.
- `"port"`: a panel-mount USB-C socket captured in a pocket. Its receptacle fills a stadium opening, flush with a
  1.2 mm back wall. It shoulders on the wall when a plug is pulled out and on the tunnel's end when one is pushed
  in, and the base holds it from below. Any wall cable plugs in, and the board can be reflashed from the back. It
  needs an internal cable (right-angle C male to panel C female, flat), and its sizes are placeholders.

`python enclosure.py --port` and `python enclosure.py --render --port` build the port variant (files get a
`_port` suffix).

## Slab change

The tongue's channel was a closed 13 × 4.6 tunnel, so the far end of the cable (a plug or socket) could not get
through it. It is now open on the tongue's front face (`slab.TONGUE_CHAN_OPEN`): the cables drop in as the back cover
goes on, and the plinth slot's front wall closes the channel again. The plinth passage is the tongue's full thickness
(13.6 × 12.4), so a USB-C plug or socket body fits through. A USB-A plug (about 16 wide) does not.

## Assembly order

1. Lay the ribbon and lead in the slab and close the back cover. The cables drop into the open tongue channel.
2. Feed the cable ends down the plinth passage and set the tongue in the slot.
3. With the body upside down, drive the two M3x12 tongue screws.
4. Lay the ribbon in its tunnel and out the rear slot, or plug it into the socket.
5. Solder the lead to the VEML7700 and slide the board into its guides, chip side to the window.
6. Fill the weight pocket.
7. Screw on the base with the 6 × M3x8 countersunk screws, then stick on the feet.

## Checks (all in `enclosure/tests/`, 37 pass)

New checks:
- The base sits flush in the rebate with 0.2 mm clearance.
- Each base insert has at least 1.5 mm of solid around it, and each countersink is flush.
- The underside is closed except at the screw holes.
- The four walls are solid from the desk up to 20 mm, except the sensor window and the rear exit.
- The tongue covers the passage, and the passage passes a USB-C plug head.
- The sensor board is captured on all sides, with the window on the chip.
- The strain-relief teeth overlap the cable path and still leave room for the ribbon.
- The port variant's socket is captured both ways.
- Both printed pieces sit flat on the bed and fit a 220 × 220 bed.

Kept and updated: the cable and lead paths are clear, the sensor window is light-tight, the tip check, and the feet
check.

## Assumptions

- Any FDM printer with a 220 × 220 bed or larger. The parts are 108 × 93 × 30 and 102 × 90 × 7.
- The heat-set insert holes are the same as the tongue's (4.0 × 6, short M3 inserts).
- Countersunk M3x8 screws (ISO 10642) for the base.
- The VEML7700 lead is soldered to the pads with no header pins, and the chip is at the board's centre (the window
  height follows `SENS_CHIP_DZ`).
- The ballast fills its pocket to 50 %. The tip-over check passes, 155 N·mm against 149 N·mm needed for a 2 N tap,
  but the margin is thin.
- The port variant's socket sizes are placeholders.

## Open questions for Ryan

- Which cable: a continuous flat cable (default), or an internal cable to a rear socket (`--port`)? What is on the
  far end? A USB-A plug won't pass the passage.
- Is the exit 39 mm right of centre at the back OK, or should the tunnel jog to the centre?
- The slot floor prints as a 20° tilted bridge (as before). Check that the tongue seats fully on a test print.
- Real sizes of the flat cable, the P4 plug and the VEML7700 clone (chip position, pad side).
