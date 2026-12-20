# 04 Quarry v4: original design. Units: metres. u -> right, v -> down.
# Structure: DIAGONAL spawns (attackers north-west, defenders south-east), both sites are pits
# (0 m) cut into a +1.5 m rim, and a +4.5 m Ridge plateau fills the centre: it blocks the
# spawn-to-spawn line and drops into both pits.
MAP = {
    "id": "04_quarry",
    "name": "Quarry",
    "version": 4,
    "route_mode": "shortest",
    "theme": "Open-cut quarry: rim roads, crusher, spoil heaps, a central ridge",
    "identity": "Diagonal map. A pit sits on the east rim, B pit on the south rim; attackers walk the long "
                "rim roads round the outside or take the Ridge (+4.5 m) through the middle, which overlooks "
                "both pits and drops into each (into A low on its west wall, 12 m from the Crusher door).",
    "areas": [
        ["Attacker Spawn", [4, 4, 16, 16], 1.5, "spawn_atk"],
        ["Defender Spawn", [88, 78, 102, 90], 1.5, "spawn_def"],
        # north rim -> A
        ["Rim", [16, 8, 42, 12], 1.5, "floor"],
        ["Weighbridge", [38, 12, 76, 16], 1.5, "floor"],
        ["Crusher", [72, 16, 76, 26], 1.5, "floor"],
        ["A Pit", [70, 26, 96, 46], 0, "site"],
        ["Haul", [94, 46, 98, 78], 1.5, "floor"],
        # west rim -> B
        ["Scarp", [8, 16, 12, 74], 1.5, "floor"],
        ["Spoil", [12, 72, 32, 76], 1.5, "floor"],
        ["B Pit", [32, 66, 56, 88], 0, "site"],
        ["Track", [56, 82, 88, 86], 1.5, "floor"],
        # ridge (mid)
        ["Path", [12, 30, 22, 36], 1.5, "floor"],
        ["Ridge", [36, 30, 60, 52], 4.5, "floor"],
        ["Workshop", [60, 58, 98, 64], 1.5, "floor"],
    ],
    "ramps": [
        [[72, 20, 76, 26], 0, 1.5, "-v"],     # Crusher down into A
        [[94, 46, 98, 52], 0, 1.5, "+v"],     # Haul down into A
        [[26, 72, 32, 76], 0, 1.5, "-u"],     # Spoil down into B
        [[56, 82, 62, 86], 0, 1.5, "+u"],     # Track down into B
        [[22, 30, 36, 36], 1.5, 4.5, "+u"],   # Ridge Ramp (attackers up onto the ridge)
        [[60, 40, 70, 46], 0, 4.5, "-u"],     # Ridge Drop A
        [[42, 52, 48, 66], 0, 4.5, "-v"],     # Ridge Drop B
        [[56, 52, 62, 64], 1.5, 4.5, "-v"],   # Workshop Stairs (defenders up onto the ridge)
    ],
    "plants": {
        "A Pit": [[83, 36], [[73, 20], [65, 43], [92, 30]]],
        "B Pit": [[44, 77], [[45, 60], [59, 84], [36, 84]]],
    },
    "cover": [
        [76, 30, 78, 32, 200], [78, 30, 80, 32, 100], [86, 38, 88, 40, 160], [90, 28, 92, 30, 100],
        [74, 42, 76, 44, 160],
        [36, 70, 38, 72, 200], [38, 70, 40, 72, 100], [48, 80, 50, 82, 160], [52, 70, 54, 72, 100],
        [34, 84, 36, 86, 100],
        [44, 38, 46, 40, 160], [52, 44, 54, 46, 100], [40, 46, 42, 48, 100],
        [24, 8, 26, 10, 100], [8, 50, 10, 52, 100], [76, 82, 78, 84, 100], [80, 60, 82, 62, 160],
    ],
    "routes": [
        ["def_to_A", "def", [[95, 84], [95, 45]], [5, 9]],
        ["def_to_B", "def", [[95, 84], [57, 83]], [5, 9]],
        ["atk_to_A_main", "atk", [[10, 10], [73, 13], [73, 27]], [11, 16]],
        ["atk_to_B_main", "atk", [[10, 10], [9, 73], [31, 73]], [11, 16]],
        ["atk_to_mid", "atk", [[10, 10], [44, 40]], [5, 9]],
        ["def_rotate_A_B", "def", [[83, 36], [95, 84], [44, 77]], [10, 18]],
        ["atk_rotate_A_B", "atk", [[73, 27], [73, 13], [10, 10], [9, 73], [31, 73]], [14, 26]],
    ],
}
