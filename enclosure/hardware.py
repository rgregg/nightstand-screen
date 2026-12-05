"""Fasteners Ryan has on hand, in one place. Measure the inserts with calipers and correct INSERT_OD / INSERT_LEN here;
every insert hole (base inserts in the plinth body, tongue inserts in the back cover) follows.

- Heat-set inserts: M3, 5 mm OD (Ryan's main stock). Hole = OD - 0.4 across, insert length + 0.5 deep (the usual for
  5 mm OD M3 inserts), then a smaller screw-tip relief so a screw that runs past the insert never bottoms out.
- Screws: M3 button head, ISO 7380 (head 5.7 across, 1.65 tall). Heads sit in flat-bottomed counterbores.
"""

# M3 heat-set insert (measure and correct)
INSERT_OD = 5.0
INSERT_LEN = 6.0
INSERT_HOLE_D = INSERT_OD - 0.4       # 4.6
INSERT_HOLE_L = INSERT_LEN + 0.5      # 6.5
TIP_RELIEF_D = 3.2                    # beyond the insert hole: room for the screw tip
TIP_RELIEF_L = 2.5
INSERT_WALL = 1.5                     # min plastic round each insert hole

# M3 button head, ISO 7380
M3_CLR_D = 3.4
BH_HEAD_D, BH_HEAD_H = 5.7, 1.65
BH_CBORE_D = BH_HEAD_D + 0.5          # 6.2: 0.25 a side
BH_CBORE_H = 2.0                      # head 1.65 sits 0.35 below the surface
MIN_UNDER_HEAD = 2.0                  # plastic between the head seat and the far face
BRIDGE_LAYER = 0.2                    # stacked-bridge layer height (print at 0.2 mm layers)
