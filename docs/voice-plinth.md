# Voice plinth

Status: second design (2026-12-10), with the mics on the front face. Not yet printed. CAD is in
`enclosure/plinth_voice.py`, and the board and speaker data with their sources is in `enclosure/respeaker.py`. The
checks are in `enclosure/tests/test_voice.py` and run with `python enclosure.py --check`. Build the STLs with
`python enclosure.py --voice` (writes to `out/voice/`). Build the pictures on this page with
`python render_voice.py`.

This variant of the [two-piece plinth](plinth-two-piece.md) holds a Seeed ReSpeaker Lite (XIAO ESP32-S3
pre-soldered) and a Seeed enclosed speaker, so the screen can be a Home Assistant voice satellite. The slab (bezel
and back cover) does not change. The plain plinth still builds and checks exactly as before: its STLs are
byte-identical.

**What changed from the first design (5f2a1b5).** The first design had the mics in the top, just behind the slab.
The screen leans back over that spot, so it shadowed speech from the bed. Now the ReSpeaker stands upright just
behind the front face, with its mics facing the bed through two holes below the screen. Print both parts again: the
first design's STLs don't fit this layout.

Kept from the plain plinth:
- the tongue slot;
- the VEML7700 pocket behind the louvred front slots (moved to the front-left corner);
- the rear panel-mount USB-C socket, with its tunnel, slack bay and cable passage;
- the body + base split on M3 button heads into 5 mm heat-set inserts;
- PETG, and the same print orientation.

There is no ballast. The plain plinth stands fine without it, and the voice one is steadier (see Checks).

![Outside, front](voice/img/voice_outside_front.png)

![Front face](voice/img/voice_front.png)

1. mic holes (Ø2, 71 apart)
2. mute button hole
3. light-sensor louvres
4. XIAO USB-C port (right wall)

![Outside, back](voice/img/voice_outside_back.png)

## Size: 108 × 93 × 39.2 mm (9.2 mm taller than the plain plinth)

The width and depth are unchanged. The height is set by the board standing on edge: the ReSpeaker's PCB is 34.0 mm
tall that way. Lying flat, as in the first design, its mics can only face up.

| Layer | mm |
|---|---|
| base under the board (the floor of its groove) | 3.2 |
| PCB, standing on its long edge | 34.0 |
| clearance over the PCB's top edge, in the top groove | 0.4 |
| top over the groove | 1.6 |
| **total** | **39.2** |

The task allowed about 40 mm. 39.2 is the least that holds the board in a groove at top and bottom and leaves a
1.6 mm top. The speaker still lies flat, cone down (2.6 under it plus 22 deep reaches 24.6), so it no longer sets the
height.

## Where everything sits

Positions are seen from the front: X to the right of centre, Y back from the slab's front face (the front face is at
Y −35, the back at +58), Z up from the desk.

| Part | Where | Notes |
|---|---|---|
| ReSpeaker Lite | Upright, long axis across, mic side forward. Centre X 9.5, Z 20.2; mic face at Y −30.8 | XIAO end on the right, XMOS end (USB-C, jack, speaker connector) on the left |
| Front wall | 2.0 thick (Y −35 to −33) | The mics sit 2.2 behind it |
| Mic holes (2 × Ø2) | X 45.0 and −26.0, Z 20.2, in the front face; 71 apart | A printed collar (9.5 OD × 6 ID × 0.6) and a foam ring seal each mic to its own hole |
| RGB + red LED | Behind the front wall at X 9.5, Z 19.0, **no window** | A collar and foam ring round both LEDs keep their light out of the board room and away from the sensor |
| Mute button | Ø4.5 hole at X 47.0, Z 8.9, chamfered outside | Press with a fingernail or a pen |
| Usr button | X 39.3, Z 9.0 | A recess in the wall's inside only; no hole |
| XIAO USB-C | Faces an 8.5 × 13 opening in the right wall, centre Y −23.9, Z 20.2 | Flash without opening anything |
| Light sensor | Front-left corner. Window X −41.4, Z 12.3; louvres X −44.2 to −38.7, Z 9.8 to 14.8 | 11.7 mm from the left mic hole. Same pocket, guides and lead path as the plain plinth, moved 42.9 left |
| Speaker | X −19.2 to 25.5, Y −2.8 to 46.8, cone face 2.6 up | Cone down in a recess in the base, firing at the desk through a Ø34 grille. The body's underside clamps its back. |
| Board mount | Grooves at top (0.6 deep) and bottom (0.8 deep), end blocks at each end | No screws in the board |
| 5 V wires | From the XIAO's 5V/GND pads, through a channel at X 31.5 to 37.5, Z 7 to 11, to the rear socket | |
| Speaker lead | Through a channel at X −22.5 to −16.5, Z 12 to 20, to the board's speaker connector | |
| Rear USB-C socket | 37 left of centre in the back face, as before | One socket powers both boards |

![Fit check, cut away](voice/img/voice_fit_cut.png)

1. ReSpeaker Lite, upright behind the front face
2. XIAO ESP32-S3
3. XIAO port in the right wall
4. speaker, cone down
5. 5 V / GND wires from the XIAO to the rear socket
6. light sensor in the front-left corner
7. rear USB-C socket

![Fit check, x-ray from the front](voice/img/voice_fit_xray.png)

1. mics, each behind its hole with a foam ring
2. LED, sealed by a collar and foam ring (no window)
3. mute button
4. light sensor
5. speaker

![Section at the LED](voice/img/voice_fit_section.png)

1. LED collar and foam ring
2. top and bottom grooves holding the PCB
3. speaker
4. grille in the base, with the foam gasket on it
5. tongue in its slot

![Section at the right mic](voice/img/voice_fit_section_mic.png)

1. mic hole in the front face
2. foam ring on the printed collar
3. PCB
4. XIAO ESP32-S3
5. Usr button recess

## Parts

| Part | Size (mm) | Source |
|---|---|---|
| Seeed ReSpeaker Lite with XIAO ESP32-S3 pre-soldered | PCB 82.0 × 34.0 × 1.5 | Seeed's KiCad STEP (ReSpeakerLitev1.1) and pinout |
| Seeed Mono Enclosed Speaker 4R 5W (SKU 114993346) | 44.6 × 49.6 × 22 ±0.5; ears 65.5 tip to tip, 3.8 thick; 150 mm lead with a 2.0 mm JST PH plug | Seeed datasheet drawing (114993346.pdf) |
| VEML7700, rear USB-C socket, inserts, screws | as the plain plinth | [plinth-two-piece.md](plinth-two-piece.md) |

## Wiring and power

```
rear USB-C socket ── VBUS ──┬── P1 5V (screen board, as before)
   (5 V / 3 A supply)       └── red wire ── XIAO 5V pad ── ReSpeaker 5 V rail (through the header)
                     ── GND ──┬── P1 GND
                              └── black wire ── XIAO GND pad
speaker lead (JST PH 2-pin) ── ReSpeaker speaker connector
```

- **Power wires:** 24–26 AWG silicone, about 90 mm, soldered to the XIAO's 5V and GND pads (on the side facing into
  the plinth). Splice them into the existing VBUS/GND pair at the rear socket.
- **Why not the USB-C pigtail from the first design:** with the board upright, its USB-C points left, and the plug
  needs 15 mm past the board's end. That space is now the light sensor's pocket, and the plug can't be put in once
  the board sits in its grooves.
- **Flashing:** do not back-feed. The XIAO's USB-C and the rear socket now share one 5 V rail. Unplug the rear
  supply before plugging a computer into the XIAO's USB-C. After the first flash, use ESPHome OTA.
- **Current at 5 V:**

| Load | A |
|---|---|
| screen board (ESP32-S3, 4.3 in backlight full) | 0.50 |
| ReSpeaker XU316 + codec | 0.20 |
| XIAO ESP32-S3, Wi-Fi peaks | 0.35 |
| amplifier, full volume, 4 Ω | 0.80 |
| **total** | **1.85** |

  That is well inside a 5 V / 3 A supply. A 5 V class-D amplifier into 4 Ω gives about 3 W, not the speaker's 5 W
  rating. That is plenty on a nightstand.

## Assembly

Hardware:

| Item | Qty | Where |
|---|---|---|
| M3 heat-set insert, 5 OD × 6 | 7 | Base-screw bosses in the body |
| M3 × 10 button head (ISO 7380) | 7 | Up through the base into those inserts |
| M3 heat-set insert + M3 × 12 button head | 2 + 2 | Tongue, as before |
| M2 × 8 self-tapping | 2 | Rear USB-C socket, as before |
| Foam ring 9.5 OD × 6 ID × 2 (new) | 3 | On the two mic collars and the LED collar |
| Foam gasket 1.5 thick, 44.6 × 49.6 with a Ø37 hole (new) | 1 | On the speaker's face, on the grille |
| Silicone wire, 24–26 AWG, red and black, about 90 mm each (new) | 2 | XIAO 5V/GND to the rear socket |
| Stick-on feet, 10 mm, **4–6 mm tall** | 4 | Base. The speaker fires into the gap they leave, so don't use thin ones. |

The board needs no screws. The first design's M2 board screws and USB-C pigtail are gone.

**A. Inserts and the empty body.** Set the body upside down. Press the 7 base-screw inserts and the 2 tongue
inserts in. Fit the light sensor and the rear socket as for the plain plinth.

![Step A](voice/img/voice_step_a.png)

1. M3 inserts
2. board room, behind the front wall
3. speaker room
4. wire channels
5. light-sensor pocket
6. rear USB-C socket

**B. Board.**
1. Solder the red and black wires to the XIAO's 5V and GND pads.
2. Stick a foam ring on each of the three collars on the front wall's inside.
3. With the body still upside down, lower the board in mic side forward, XIAO end at the right-wall port. Let its
   edge drop into the top's groove between the end blocks. The mics and buttons slide past the foam rings and
   recesses on the way in.
4. Run the wires through their channel to the rear socket and splice them to VBUS/GND.

The picture shows the body the right way up, seen from behind, with the board lifted out above its room.

![Step B](voice/img/voice_step_b.png)

1. collar (one per mic, one round the LED)
2. foam rings
3. top groove
4. end blocks
5. Usr button recess
6. relief under the XIAO port
7. ReSpeaker Lite
8. XIAO ESP32-S3
9. 5V / GND pads
10. light sensor

**C. Speaker.**
1. Plug the speaker lead into the board's speaker connector, through its channel.
2. Set the speaker cone up (in this upside-down view) under the clamp, ears free in their pocket.
3. Lay the foam gasket on its face.

![Step C](voice/img/voice_step_c.png)

1. speaker
2. ear in its pocket (not screwed)
3. foam gasket
4. speaker lead
5. 5 V / GND pair

**D. Base.**
1. Put the base on. Its recess drops over the speaker, its groove takes the board's other edge, and its tabs fill the
   rim notches in front of the board and at the XIAO port.
2. Fit the 7 M3 × 10 screws.
3. Stick on the feet.

![Base](voice/img/voice_parts_base.png)

1. M3 × 10 base screws (7)
2. speaker recess
3. foam gasket
4. grille
5. groove for the board's bottom edge
6. tabs that fill the rim notches
7. feet, 4–6 mm tall

## Checks

`tests/test_voice.py`, plus every plain-plinth check re-run on the voice assembly:
- The plain plinth is unchanged (its STLs are byte-identical to the printed ones).
- Size is as above.
- No part collides with another part or the body.
- Board: upright behind the front face, held by both grooves and the end blocks. It drops into place with the body
  upside down: every board part, swept along its path, clears the body, with at least 0.3 between mics and collars.
- Mics: each sealed to its own hole in the front face.
- LED: sealed, no window, and the sensor pocket's wall beside it is solid.
- Buttons: the mute button can be reached, and the Usr button has room.
- Light sensor: in the front-left corner, its louvres clear of the mic holes, light-tight, lead path clear.
- Front face: no openings other than the mics, mute and louvres.
- Speaker: clamped over the grille.
- XIAO: its USB-C can be reached from outside.
- Wire channels are clear.
- The tongue screws' driver clears the board.
- Base screws clear the speaker, the feet and every lip.
- The underside is closed, and the right wall has no openings except the XIAO port.
- Print orientation is unchanged.
- **Tip-over:** with no ballast, a push at the screen centre needs 1.49 N to tip the voice plinth back, against
  0.96 N for the plain plinth. It is taller, but the solid top over the speaker, the board and the speaker add weight
  behind the front feet.

## Open questions (with recommendations)

1. **Which XIAO pads are 5V and GND?** On the XIAO they sit next to each other at the end of one pin row, on the side
   facing into the plinth. *Recommend:* check with a meter on the board you get before soldering.
2. **Are the mics top-port?** Seeed's STEP shows no PCB hole under either mic, so the model assumes they hear
   through their tops, which now face the front holes. *Recommend:* check with a light behind the board before
   printing. If they are bottom-port, the board must turn round (mics facing back), which needs a new layout.
3. **Mic port length.** Each mic hears through 2.0 mm of wall plus a 0.6 collar and the foam ring. *Recommend:* keep
   it. If wake-word pickup is poor, the wall can go to 1.5.
4. **Sliding the board over the foam.** The rings are compressed 20 % as the board drops in. *Recommend:* soft
   closed-cell foam, with a dab of glue to keep each ring on its collar.
5. **XIAO header height.** The header stand-off and the XIAO's USB-C height are estimates. *Recommend:* measure the
   board you get. The right-wall port is 8.5 × 13, sized for a cable's overmold, so 1–2 mm of error still lets a plug
   in.
6. **LED window.** *Recommend none (built).* The LED now faces the bed, so any window would glow at you at night.
   Show the assistant state on the screen instead. `LED_WINDOW = "skin"` or `"slot"` in `plinth_voice.py` opens one.
7. **Keep the XIAO port open?** *Recommend yes.* It is a small hole on the right side and lets you flash without
   opening the plinth.
8. **Back-feed when flashing.** *Recommend:* unplug the rear supply before connecting a computer. A Schottky diode
   in the red wire would make it safe, but it drops about 0.3 V. Leave it out unless back-feeding becomes a problem.
9. **XIAO LEDs and the light sensor.** The XIAO's charge and user LEDs are in the board room, and some light might
   reach the sensor through the cable passage. *Recommend:* if the light reading drifts at night, cover them with a
   dab of black paint or tape.

## Notes for the ESPHome config (not done here)

- The mute and Usr buttons reach the XIAO only if they are bridged to D3/D2 as Seeed's wiki describes. Otherwise
  they act only on the XMOS. Mute can also be driven from Home Assistant.
- The ReSpeaker's LED is hidden. Show the assistant state (listening, thinking, speaking) on the screen itself.
- The ReSpeaker is fed 5 V through the XIAO's 5V pad.
- Don't back-feed: unplug the rear supply before connecting a computer to the XIAO.
- The XIAO's FPC antenna, if fitted, can lie on the speaker's back. Keep it away from the screen board's ESP32
  antenna.
