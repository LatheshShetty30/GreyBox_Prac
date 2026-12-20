# 06 Rail Yard v3: original design. Units: metres. u -> right, v -> down.
# Structure: END-TO-END (west to east), CENTRED. Three long lanes, but the middle one now ends
# at the Turntable in front of a solid Engine Shed, so the spawns can no longer see each other
# down the Signal Line (v1: 4,550 open sightline pairs). A and B are no longer pressed against
# the defender spawn (v1: 2.1 s).
MAP = {
    "id": "06_rail_yard",
    "name": "Rail Yard",
    "version": 3,
    "route_mode": "shortest",
    "theme": "Freight yard: long tracks, turntable, engine shed, coal siding",
    "identity": "Horizontal map with three long lanes. The north Freight Line ends at A, the south Coal Line "
                "at B (bigger, further west). The middle Signal Line feeds the Turntable, which switches "
                "north to A and south to B; the Engine Shed behind it is solid. v3: the Signal Box branch "
                "gives A a second door on its south side, and the B Switch enters B from the west, 10 m+ from"
                " the south choke.",
    "areas": [
        ["Attacker Spawn", [4, 38, 16, 54], 0, "spawn_atk"],
        ["Defender Spawn", [112, 36, 124, 52], 0, "spawn_def"],
        # north lane -> A
        ["North Track", [8, 8, 14, 38], 0, "floor"],
        ["Freight Line", [14, 8, 60, 14], 0, "floor"],
        ["Water Tower", [56, 12, 76, 18], 0, "floor"],
        ["A Site", [76, 6, 100, 28], 0, "site"],
        ["A Switch", [62, 18, 68, 36], 0, "floor"],
        # middle lane -> turntable
        ["Signal Line", [16, 44, 36, 50], 0, "floor"],
        ["Turntable", [36, 30, 52, 62], 0, "floor"],
        ["_switch_n", [52, 30, 68, 36], 0, "floor"],
        # v3: second way into A, from the north switch along the signal box to a door in A's south wall
        ["Signal Box", [68, 30, 88, 36], 0, "floor"],
        ["_box_door", [84, 28, 88, 30], 0, "floor"],
        ["B Switch", [40, 62, 46, 78], 0, "floor"],
        ["_switch_s", [46, 72, 68, 78], 0, "floor"],
        # south lane -> B
        ["South Track", [8, 54, 14, 96], 0, "floor"],
        ["Coal Line", [14, 90, 74, 96], 0, "floor"],
        ["B Choke", [68, 88, 74, 90], 0, "floor"],
        ["B Site", [68, 64, 94, 88], 0, "site"],
        # defender side
        ["Depot North", [118, 22, 124, 36], 0, "floor"],
        ["Water Yard", [100, 16, 124, 22], 0, "floor"],
        ["Engine Road", [90, 42, 112, 48], 0, "floor"],
        ["Inspection Pit", [90, 28, 96, 42], 0, "floor"],
        ["Depot South", [112, 52, 118, 74], 0, "floor"],
        ["Coal Siding", [94, 68, 112, 74], 0, "floor"],
    ],
    "ramps": [],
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
