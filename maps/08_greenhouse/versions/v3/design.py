# 08 Greenhouse v3: original design. Units: metres. u -> right, v -> down.
# Structure: END-TO-END (west to east), CENTRED, 3 sites stacked north-centre-south. The solid
# Palm House stands between B and the defender spawn, so defenders go round it (v1: 1.9 s to B,
# and the attacker spawn could see into B).
MAP = {
    "id": "08_greenhouse",
    "name": "Greenhouse",
    "version": 3,
    "route_mode": "shortest",
    "theme": "Botanical glasshouses: palm house, orchid room, fountain court, fern and cactus walks",
    "identity": "West-to-east 3-site map. A (north) and C (south) sit at the end of long outer paths; B in "
                "the centre is contested early: attackers reach it by Arch South off the Fountain Court or by"
                " the Glass Passage, which also has a door into A; Seedling Row drops from Arch South into C."
                " Defenders go round either side of the solid Palm House.",
    "areas": [
        ["Attacker Spawn", [4, 44, 16, 60], 0, "spawn_atk"],
        ["Defender Spawn", [118, 44, 130, 60], 0, "spawn_def"],
        # north -> A
        ["West Path", [8, 14, 14, 44], 0, "floor"],
        ["Orchid Room", [14, 14, 46, 20], 0, "floor"],
        ["_orchid_jog", [42, 10, 48, 20], 0, "floor"],
        ["Seed Walk", [48, 10, 76, 16], 0, "floor"],
        ["A Site", [76, 8, 100, 28], 0, "site"],
        ["East Path", [118, 14, 124, 44], 0, "floor"],
        ["Tool Shed", [100, 14, 118, 20], 0, "floor"],
        # centre -> B
        ["Cold Frame", [16, 52, 24, 74], 0, "floor"],
        ["Potting Shed", [24, 68, 46, 74], 0, "floor"],
        ["Fountain Court", [38, 40, 56, 64], 0, "floor"],
        ["Vine Arch", [40, 20, 46, 40], 0, "floor"],
        ["Arch North", [56, 42, 68, 48], 0, "floor"],
        # v3: Arch North no longer opens onto B; it turns north into the Glass Passage, which has
        # a door into A's south side and one into B's north side. Seedling Row drops from Arch South to C.
        ["Glass Passage", [62, 28, 80, 34], 0, "floor"],
        ["_glass_stem", [62, 34, 68, 42], 0, "floor"],
        ["_b_north_door", [76, 34, 80, 42], 0, "floor"],
        ["Seedling Row", [66, 62, 72, 74], 0, "floor"],
        ["Arch South", [56, 56, 72, 62], 0, "floor"],
        ["B Site", [72, 42, 92, 62], 0, "site"],
        ["Fern Walk", [90, 30, 118, 36], 0, "floor"],
        ["_fern_link", [88, 36, 94, 42], 0, "floor"],
        ["Cactus Walk", [96, 68, 118, 74], 0, "floor"],
        ["_cactus_link", [90, 62, 96, 74], 0, "floor"],
        # south -> C
        ["South Path", [8, 60, 14, 88], 0, "floor"],
        ["Lily Lane", [14, 82, 46, 88], 0, "floor"],
        ["_lily_jog", [42, 82, 48, 92], 0, "floor"],
        ["Moss Walk", [48, 86, 66, 92], 0, "floor"],
        ["Lily Arch", [40, 64, 46, 82], 0, "floor"],
        ["C Site", [66, 74, 94, 98], 0, "site"],
        ["Cactus Path", [118, 60, 124, 86], 0, "floor"],
        ["Pond Walk", [94, 80, 118, 86], 0, "floor"],
    ],
    "ramps": [],
    "cover": [
        [80, 12, 82, 14, 200], [82, 12, 84, 14, 100], [92, 20, 94, 22, 160], [96, 10, 98, 12, 100],
        [78, 24, 80, 26, 100],
        [76, 46, 78, 48, 200], [78, 46, 80, 48, 100], [86, 54, 88, 56, 160], [82, 58, 84, 60, 100],
        [70, 80, 72, 82, 200], [72, 80, 74, 82, 100], [86, 90, 88, 92, 160], [90, 78, 92, 80, 100],
        [78, 94, 80, 96, 100],
        [44, 46, 46, 48, 160], [50, 56, 52, 58, 100], [36, 16, 38, 18, 100], [34, 84, 36, 86, 100],
        [108, 32, 110, 34, 100], [98, 70, 100, 72, 100],
    ],
    "routes": [
        ["def_to_A", "def", [[124, 52], [101, 17]], [5, 10]],
        ["def_to_B", "def", [[124, 52], [89, 43]], [5, 10]],
        ["def_to_C", "def", [[124, 52], [95, 83]], [5, 10]],
        ["atk_to_A_main", "atk", [[10, 52], [11, 17], [45, 17], [75, 13]], [11, 16]],
        ["atk_to_B", "atk", [[10, 52], [20, 71], [43, 71], [71, 59]], [9, 14]],
        ["atk_to_C_main", "atk", [[10, 52], [11, 85], [45, 85], [65, 89]], [11, 16]],
        ["atk_to_mid", "atk", [[10, 52], [47, 52]], [5, 9]],
        ["def_rotate_A_C", "def", [[100, 17], [121, 17], [121, 83], [95, 83]], [10, 18]],
        ["atk_rotate_A_C", "atk", [[75, 13], [45, 17], [43, 40], [43, 64], [45, 85], [65, 89]], [14, 26]],
    ],
}
