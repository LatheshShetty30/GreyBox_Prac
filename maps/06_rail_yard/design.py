# 06 Rail Yard v4: original design. Units: metres. u -> right, v -> down.
# Structure: END-TO-END (west to east), CENTRED. Three long lanes, but the middle one now ends
# at the Turntable in front of a solid Engine Shed, so the spawns can no longer see each other
# down the Signal (v1: 4,550 open sightline pairs). A and B are no longer pressed against
# the defender spawn (v1: 2.1 s).
MAP = {
    "id": "06_rail_yard",
    "name": "Rail Yard",
    "version": 4,
    "route_mode": "shortest",
    "theme": "Freight yard: long tracks, turntable, engine shed, coal siding",
    "identity": "Horizontal map with three long lanes. The north Freight ends at A, the south Coal "
                "at B (bigger, further west). The middle Signal feeds the Turntable, which switches "
                "north to A and south to B; the Engine Shed behind it is solid. v3: the Cabin branch "
                "gives A a second door on its south side, and the B Switch enters B from the west, 10 m+ from"
                " the south choke.",
    "areas": [
        ["Attacker Spawn", [4, 38, 16, 54], 0, "spawn_atk"],
        ["Defender Spawn", [112, 36, 124, 52], 0, "spawn_def"],
        # north lane -> A
        ["North Track", [10, 10, 14, 38], 0, "floor"],
        ["Freight", [14, 10, 60, 14], 0, "floor"],
        ["Tower", [56, 12, 76, 18], 0, "floor"],
        ["A Site", [76, 6, 100, 28], 0, "site"],
        ["Platform", [94, 6, 100, 16], 1.5, "floor"],
        ["A Switch", [62, 18, 68, 36], 0, "floor"],
        # middle lane -> turntable
        ["Signal", [16, 44, 36, 50], 0, "floor"],
        ["Turntable", [36, 30, 52, 62], 0, "floor"],
        ["_switch_n", [52, 30, 68, 36], 0, "floor"],
        # v3: second way into A, from the north switch along the signal box to a door in A's south wall
        ["Cabin", [68, 30, 88, 36], 0, "floor"],
        ["_box_door", [84, 28, 88, 30], 0, "floor"],
        ["B Switch", [40, 62, 46, 78], 1.5, "floor"],
        ["_switch_s", [46, 72, 68, 78], 1.5, "floor"],
        # south lane -> B
        ["South Track", [10, 54, 14, 96], 0, "floor"],
        ["Coal", [14, 92, 74, 96], 0, "floor"],
        ["B Choke", [68, 88, 74, 92], 0, "floor"],
        ["B Site", [68, 64, 94, 88], 0, "site"],
        ["Loader", [88, 82, 94, 88], 1.5, "floor"],
        # defender side
        ["Depot", [120, 22, 124, 36], 0, "floor"],
        ["Tank", [100, 16, 124, 22], 0, "floor"],
        ["Engine", [90, 42, 112, 48], 0, "floor"],
        ["Pit", [92, 28, 96, 42], 0, "floor"],
        ["Sheds", [114, 52, 118, 74], 0, "floor"],
        ["Siding", [94, 70, 118, 74], 0, "floor"],
    ],
    "ramps": [
        [[40, 62, 46, 68], 0, 1.5, "+v"],       # turntable up onto the south embankment
        [[62, 72, 68, 78], 0, 1.5, "-u"],       # embankment down into B (v4 vertical entrance)
        [[94, 16, 100, 20], 0, 1.5, "-v"],      # A up to the Platform
        [[88, 76, 94, 82], 0, 1.5, "+v"],       # B up to the Loader
    ],
    "plants": {
        "A Site": [[86, 18], [[97, 10], [86, 33], [72, 15]]],
        "B Site": [[80, 76], [[91, 85], [65, 75], [69, 88.5]]],
    },
    "cover": [
        [80, 10, 82, 12, 200], [82, 10, 84, 12, 100], [92, 18, 94, 20, 160], [86, 24, 88, 26, 100],
        [96, 8, 98, 10, 200],
        [70, 66, 72, 68, 200], [72, 66, 74, 68, 100], [84, 74, 86, 76, 160], [88, 64, 90, 66, 100],
        [76, 80, 78, 82, 160],
        [42, 38, 44, 40, 160], [46, 52, 48, 54, 100], [40, 48, 42, 50, 100],
        [30, 10, 32, 12, 100], [36, 92, 38, 94, 100], [32, 46, 34, 48, 160],
    ],
    "routes": [
        ["def_to_A", "def", [[118, 44], [101, 19]], [5, 9]],
        ["def_to_B", "def", [[118, 44], [91, 71]], [5, 9]],
        ["atk_to_A_main", "atk", [[10, 46], [11, 11], [75, 15]], [11, 16]],
        ["atk_to_B_main", "atk", [[10, 46], [11, 93], [71, 89]], [11, 16]],
        ["atk_to_mid", "atk", [[10, 46], [46, 46]], [5, 9]],
        ["def_rotate_A_B", "def", [[98, 26], [99, 45], [115, 45], [91, 71]], [8, 16]],
        ["atk_rotate_A_B", "atk", [[75, 15], [59, 22], [43, 64], [43, 75], [67, 75]], [14, 26]],
    ],
}
