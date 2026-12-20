# 06 Rail Yard: original design. Units: metres. u -> right, v -> down.
# Orientation differs from the other maps: ATTACKERS on the LEFT, DEFENDERS on the RIGHT.
MAP = {
    "id": "06_rail_yard",
    "name": "Rail Yard",
    "version": 1,
    "theme": "Freight yard: long tracks, turntable, engine sheds",
    "identity": "Horizontal map with three very long parallel lanes. A is at the far end of the north "
                "track, B at the far end of the south track; the central Turntable connects to both sites "
                "through short switches. Two crossovers let attackers change lane mid-way.",
    "areas": [
        ["Attacker Spawn", [4, 40, 16, 56], 0, "spawn_atk"],
        ["Defender Spawn", [108, 40, 120, 56], 0, "spawn_def"],
        ["Marshalling Yard", [16, 36, 34, 60], 0, "floor"],
        # north lane -> A
        ["North Track", [24, 16, 30, 36], 0, "floor"],
        ["Freight Line", [24, 10, 74, 16], 0, "floor"],
        ["A Site", [74, 6, 100, 30], 0, "site"],
        ["Water Tower", [30, 26, 56, 30], 0, "floor"],
        ["Tower Cut", [56, 26, 62, 38], 0, "floor"],
        # south lane -> B
        ["South Track", [24, 60, 30, 80], 0, "floor"],
        ["Coal Line", [24, 80, 74, 86], 0, "floor"],
        ["B Site", [74, 66, 100, 90], 0, "site"],
        ["Sand Hopper", [30, 66, 56, 70], 0, "floor"],
        ["Hopper Cut", [56, 58, 62, 70], 0, "floor"],
        # middle lane -> turntable
        ["Signal Line", [34, 45, 56, 51], 0, "floor"],
        ["Turntable", [56, 38, 72, 58], 0, "floor"],
        ["A Switch", [70, 30, 76, 38], 0, "floor"],
        ["B Switch", [70, 58, 76, 66], 0, "floor"],
        # defender side
        ["Depot North", [100, 24, 112, 40], 0, "floor"],
        ["Depot South", [100, 56, 112, 72], 0, "floor"],
        ["Engine Shed", [72, 46, 108, 50], 0, "floor"],
    ],
    "ramps": [],
    "cover": [
        [80, 12, 82, 14, 200], [82, 12, 84, 14, 100], [92, 20, 94, 22, 160], [78, 24, 80, 26, 100],
        [96, 10, 98, 12, 200],
        [80, 82, 82, 84, 200], [82, 82, 84, 84, 100], [92, 74, 94, 76, 160], [78, 70, 80, 72, 100],
        [96, 84, 98, 86, 200],
        [62, 44, 64, 46, 160], [66, 52, 68, 54, 100],
        [24, 44, 26, 46, 160],
        [50, 12, 52, 14, 100], [50, 82, 52, 84, 100],
    ],
    "routes": [
        ["def_to_A", "def", [[114, 48], [110, 40], [104, 30], [87, 22]], [5, 9]],
        ["def_to_B", "def", [[114, 48], [110, 56], [104, 66], [87, 74]], [5, 9]],
        ["atk_to_A_main", "atk", [[10, 48], [20, 44], [27, 36], [27, 15], [74, 15]], [11, 16]],
        ["atk_to_B_main", "atk", [[10, 48], [20, 52], [27, 60], [27, 81], [74, 81]], [11, 16]],
        ["atk_to_mid", "atk", [[10, 48], [34, 48], [58, 48]], [5, 9]],
        ["def_rotate_A_B", "def", [[84, 28], [75, 29], [71, 33], [71, 63], [75, 67], [84, 68]], [8, 16]],
        ["atk_rotate_A_B", "atk", [[60, 15], [27, 15], [27, 36], [27, 60], [27, 81], [60, 81]], [14, 26]],
    ],
}
