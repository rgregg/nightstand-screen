# Voice plinth

Status: first design (2026-12-10), not yet printed. CAD is in `enclosure/plinth_voice.py`, and the board and speaker
data with their sources is in `enclosure/respeaker.py`. The checks are in `enclosure/tests/test_voice.py` and run with
`python enclosure.py --check`. Build the STLs with `python enclosure.py --voice` (writes to `out/voice/`). Build the
pictures on this page with `python render_voice.py`.

This variant of the [two-piece plinth](plinth-two-piece.md) holds a Seeed ReSpeaker Lite (XIAO ESP32-S3
pre-soldered) and a Seeed enclosed speaker, so the screen can be a Home Assistant voice satellite. The slab (bezel
and back cover) does not change. The plain plinth still builds and checks exactly as before.

Kept from the plain plinth:
- the tongue slot;
- the VEML7700 pocket behind the louvred front slots;
- the rear panel-mount USB-C socket, with its tunnel, slack bay and cable passage;
- the body + base split on M3 button heads into 5 mm heat-set inserts.

The ballast pockets are gone. The plain plinth stands fine without ballast, so that space now holds the board and
the speaker.

![Outside, front](voice/img/voice_outside_front.png)

## Size: 108 × 93 × 32.6 mm (2.6 mm taller)

The width and depth are unchanged. The height goes from 30 to 32.6 mm, because the speaker can only lie flat:
- It is 44.6 × 49.6 with its sound on the 44.6 × 49.6 face, and 22 deep.
- On edge it would need a plinth about 50 mm tall.
- The inside (102 × 87) can't fit the 82 × 34 board and the speaker side by side, so the speaker goes under the
  board's middle.
- Under the middle, the board's underside has nothing taller than 1.7 mm.

The stack is:

| Layer | mm |
|---|---|
| base floor (the grille) | 1.6 |
| foam gasket, compressed | 1.0 |
| speaker | 22.0 |
| clearance | 0.7 |
| board's underside parts (caps) | 1.7 |
| PCB | 1.6 |
| mic gap (mics 1.28 + foam ring) | 2.0 |
| top | 2.0 |
| **total** | **32.6** |

## Where everything sits

Positions are seen from the front: X to the right of centre, Y back from the slab's front face (the front face is at
Y −35, the back at +58), Z up from the desk.

| Part | Where | Notes |
|---|---|---|
| ReSpeaker Lite | Centre (8, 18), mic side up, mic face 2 mm under the top, long axis across | XIAO end on the right, XMOS end on the left over the slack bay |
| Mic holes (2 × Ø2) | (43.5, 18) and (−27.5, 18) in the top, 71 apart | A printed collar and a foam ring seal each mic to its own hole |
| RGB + red LED | Under a 1.6 × 4.4 slot at (8, 16.8), just behind the slab | A printed light collar from the top to 0.2 above the PCB walls both LEDs in. No light can reach the sensor pocket. |
| Mute button | Ø4.5 hole at (45.5, 6.7) | Press with a fingernail or a pen. The Usr button gets a recess only. |
| XIAO USB-C | Faces a 13 × 8.5 opening in the right wall, centre 21.7 up | Flash without opening anything |
| Speaker | x −19..25, y −3..47, cone face 2.6 up | Cone down in a recess in the base, firing through a Ø34 grille at the desk |
| Board screws | 2 × M2 × 4 at (47.7, 2.3) and (47.7, 33.7) | From below, into standoffs under the top |
| Board pins and post | Pins at (−31.7, 2.3 / 33.7); post on the base at (−22.5, 23.5) | Locate and hold the XMOS end, whose screw side is crowded by the USB-C and jack |
| Power pigtail | Into the board's USB-C at (−34, 29), 25.4 up | 15 mm of plug room past the socket |
| Rear USB-C socket | 37 left of centre in the back face, as before | One socket powers both boards |
| Light sensor | Front pocket, as before | |

![Fit check, cut away](voice/img/voice_fit_top.png)

1. ReSpeaker Lite, mic side up
2. mic holes with foam rings
3. LED light collar and slot
4. standoffs (M2 screws at the XIAO end, pins at the XMOS end)
5. USB-C power pigtail in the board's USB-C
6. speaker, cone down
7. clamp bar on the speaker's back
8. light sensor in its pocket

![Fit check, x-ray from the back](voice/img/voice_fit_xray.png)

1. XIAO ESP32-S3 and its USB-C
2. XIAO port in the right wall
3. rear USB-C socket
4. power pigtail
5. speaker
6. light sensor

![Section through the speaker](voice/img/voice_fit_section.png)

1. speaker
2. grille in the base, with the foam gasket on it
3. ReSpeaker board, 2 mm under the top
4. light sensor
5. tongue in its slot

![Top](voice/img/voice_top.png)

1. mic holes
2. LED slot (just behind the screen)
3. mute button hole
4. XIAO USB-C port (right wall)
5. rear USB-C power socket

## Parts

| Part | Size (mm) | Source |
|---|---|---|
| Seeed ReSpeaker Lite with XIAO ESP32-S3 pre-soldered | PCB 82.0 × 34.0 × 1.5; holes Ø2.54 at ±39.74, ±15.72 from centre | Seeed's KiCad STEP (ReSpeakerLitev1.1) and pinout |
| Seeed Mono Enclosed Speaker 4R 5W (SKU 114993346) | 44.6 × 49.6 × 22 ±0.5; ears 65.5 tip to tip, 2 × Ø3.5 on 57.5 centres, 3.8 thick; 150 mm lead with a 2.0 mm JST PH plug | Seeed datasheet drawing (114993346.pdf) |
| VEML7700, rear USB-C socket, inserts, screws | as the plain plinth | [plinth-two-piece.md](plinth-two-piece.md) |

The speaker's datasheet drawing settles the pocket:
- It fires from the 44.6 × 49.6 face. The cone is about Ø36.
- The ears stand off that face's long sides (3.2 to 7.0 from it). The ears are not screwed down: the body clamps the
  speaker's back, so they sit free in a pocket.
- The lead leaves near an ear and reaches the board's 2-pin JST PH speaker connector with room to spare. The
  connector is on the XMOS side, top entry.

## Wiring and power

```
rear USB-C socket ── VBUS ──┬── P1 5V (screen board, as before)
   (5 V / 3 A supply)       └── USB-C plug pigtail ── ReSpeaker Lite USB-C ── XIAO 5V (on the board)
                     ── GND ──┬── P1 GND
                              └── pigtail GND
speaker lead (JST PH 2-pin) ── ReSpeaker speaker connector
```

- **Pigtail:** a short USB-C plug with only VBUS and GND wired (24–26 AWG silicone, about 80 mm). It powers the
  ReSpeaker through its own USB-C. The board's USB-C has its own 5.1 kΩ sink resistors, so a plain 5 V feed works.
  Splice it into the existing VBUS/GND pair at the rear socket.
- **Flashing:** do not back-feed. Unplug the rear supply before plugging a computer into the XIAO's USB-C. Both feed
  the same 5 V rail. After the first flash, use ESPHome OTA.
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

Hardware, all from the plain plinth's stock except where noted:

| Item | Qty | Where |
|---|---|---|
| M3 heat-set insert, 5 OD × 6 | 7 | Base-screw bosses in the body (one more than the plain plinth) |
| M3 × 10 button head (ISO 7380) | 7 | Up through the base into those inserts |
| M3 heat-set insert + M3 × 12 button head | 2 + 2 | Tongue, as before |
| M2 × 8 self-tapping | 2 | Rear USB-C socket, as before |
| M2 × 4 self-tapping (new) | 2 | ReSpeaker, XIAO end |
| Foam ring 9.5 OD × 6 ID × 2 (new) | 2 | Between each mic collar and the PCB |
| Foam gasket 1.5 thick, 44.6 × 49.6 with a Ø37 hole (new) | 1 | On the speaker's face, on the grille |
| USB-C plug pigtail (new) | 1 | Rear socket to the ReSpeaker |
| Stick-on feet, 10 mm, **4–6 mm tall** | 4 | Base. The speaker fires into the gap they leave, so don't use thin ones. |

**A. Inserts and the empty body.** Set the body upside down. Press the 7 base-screw inserts and the 2 tongue inserts
in, as for the plain plinth.

![Step A](voice/img/voice_step_a.png)

1. M3 inserts
2. M2 standoffs (XIAO end)
3. locating pins (XMOS end)
4. mic collars
5. LED light collar
6. Usr button recess
7. speaker clamp bar
8. XIAO port

**B. Board.**
1. Stick a foam ring on each mic collar.
2. Plug the power pigtail into the ReSpeaker's USB-C.
3. Lay the board in mic side down: the XMOS end's holes over the pins, and the XIAO's USB-C at the right-wall port.
4. Drive two M2 × 4 screws through the XIAO end's holes into the standoffs. Snug only: they're tapping plastic.
5. Route the pigtail along the slack bay to the rear socket and splice it to VBUS/GND.

![Step B](voice/img/voice_step_b.png)

1. foam rings
2. ReSpeaker Lite
3. XIAO ESP32-S3
4. M2 × 4 screws
5. power pigtail
6. speaker connector

**C. Speaker.**
1. Plug the speaker lead into the board's speaker connector.
2. Set the speaker cone up (in this upside-down view) under the clamp, ears free in their pocket.
3. Lay the foam gasket on its face.

![Step C](voice/img/voice_step_c.png)

1. speaker
2. ear in its pocket (not screwed)
3. foam gasket
4. speaker connector

**D. Base.**
1. Put the base on. Its recess drops over the speaker, and the post comes up under the board's XMOS end.
2. Fit the 7 M3 × 10 screws.
3. Stick on the feet.

![Base](voice/img/voice_parts_base.png)

1. M3 × 10 base screws (7)
2. speaker recess
3. foam gasket
4. grille
5. post under the board's XMOS end
6. feet, 4–6 mm tall

## Checks

`tests/test_voice.py`, plus every plain-plinth check re-run on the voice assembly:
- The plain plinth is unchanged.
- Size is as above.
- No part collides with another part or the body.
- Board: held by its screws, pins and post, and the M2 screws and driver reach.
- Mics: each sealed to its own hole.
- LED: walled in, with no light path to the sensor pocket.
- Buttons: the mute button can be reached, and the Usr button has room.
- Speaker: clamped over the grille.
- XIAO: its USB-C can be reached from outside.
- Plug room for the pigtail.
- Base screws clear the speaker, the feet and every lip.
- The underside is closed, and the right wall has no openings except the XIAO port.
- Print orientation is unchanged.
- **Tip-over:** with no ballast, a push at the screen centre needs 1.36 N to tip the voice plinth back, against
  0.96 N for the plain plinth. The speaker and board sit low and behind the slab, so it is steadier than the plain
  one.

## Open questions (with recommendations)

1. **Are the mics top-port?** Seeed's STEP shows no PCB hole under either mic, so the model assumes they hear through
   their tops (through the lid's pinholes). *Recommend:* check with a light behind the board before printing. If they
   are bottom-port, the holes have to move to the base side.
2. **XIAO header height.** The header stand-off (2.5 mm) and the XIAO's USB-C height are estimates. *Recommend:*
   measure the board you get. The right-wall port is 13 × 8.5 around a 9 × 3.3 receptacle, sized for a cable's
   overmold, so a height error of 1–2 mm still lets a plug in.
3. **Speaker direction.** *Recommend down-firing, as built.* It is the only layout that keeps 32.6 mm. The
   alternatives are a rear-exit plenum (+4 mm) or a tall plinth with a rear-firing speaker (50+ mm).
4. **LED window.** *Recommend the slot (built):* a dim glow just behind the screen, invisible from the bed. Other
   options are a 0.4 mm skin (light only) or nothing (`LED_WINDOW` in `plinth_voice.py`).
5. **Keep the XIAO port open?** *Recommend yes.* It is a small hole on the right side and lets you flash without
   opening the plinth. It could be closed with a cap if you prefer.
6. **Ballast.** None. The voice plinth is steadier than the plain one. *Recommend:* leave it out.
7. **Power to the ReSpeaker.** *Recommend the USB-C pigtail.* The alternative is soldering to the board's 5 V
   pads. The pigtail is reversible and keeps the board's USB-C protection.

## Notes for the ESPHome config (not done here)

- The mute and Usr buttons reach the XIAO only if they are bridged to D3/D2 as Seeed's wiki describes. Otherwise
  they act only on the XMOS. Mute can also be driven from Home Assistant.
- The ReSpeaker's LED is hidden behind the screen. Show the assistant state (listening, thinking, speaking) on the
  screen itself.
- The ReSpeaker is 5 V only, through its USB-C, and the XIAO is fed from it.
- Don't back-feed: unplug the rear supply before connecting a computer to the XIAO.
- The XIAO's FPC antenna, if fitted, can lie flat on the speaker's back. Keep it away from the screen board's ESP32
  antenna.
