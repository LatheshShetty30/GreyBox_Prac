# 09 Airfield v3: original design. Units: metres. u -> right, v -> down.
# Structure: END-TO-END, OFFSET, long range. The spawns are 20 m apart sideways. The open apron runs east-west across the middle,
# but the solid Terminal (defender side) and Fuel Depot (attacker side) stand between it and the
# spawns, so the long sightlines are across the apron, never spawn to spawn (v1: 8,644 pairs).
MAP = {
    "id": "09_airfield",
    "name": "Airfield",
    "version": 3,
    "route_mode": "shortest",
    "theme": "Regional airfield: hangars, terminal, fuel depot, taxiways, apron",
    "identity": "Long-range map. A Hangar (west, lower) and B Hangar (east, higher) are reached by long outer"
                " roads; the wide Apron through the middle links both hangars through taxi doors set up the "
                "hangar sides, 12 m+ from the main chokes, with crates breaking its 60 m sightlines.",
    "areas": [
        ["Defender Spawn", [44, 4, 60, 14], 0, "spawn_def"],
        ["Attacker Spawn", [64, 96, 80, 106], 0, "spawn_atk"],
        # defender side
        ["Taxiway West", [10, 6, 44, 10], 0, "floor"],
        ["A Back Door", [10, 10, 16, 14], 0, "floor"],
        ["Taxiway East", [60, 6, 118, 10], 0, "floor"],
        ["B Back Door", [102, 10, 108, 14], 0, "floor"],
        ["Gate 3", [80, 10, 86, 44], 0, "floor"],
        # hangars
        ["A Hangar", [4, 14, 28, 50], 0, "site"],
        ["B Hangar", [100, 14, 126, 38], 0, "site"],
        # apron (mid)
        ["Apron", [32, 44, 108, 58], 0, "floor"],
        # v3: the taxi doors moved up the hangar sides, so each hangar has two fronts 12 m+ apart
        ["A Taxi Lane", [32, 30, 36, 44], 0, "floor"],
        ["A Taxi Door", [28, 30, 32, 36], 0, "floor"],
        ["B Taxi Lane", [94, 22, 98, 44], 0, "floor"],
        ["B Taxi Door", [98, 22, 100, 28], 0, "floor"],
        ["Apron West", [20, 52, 32, 58], 0, "floor"],
        # attacker side
        ["Cargo Road", [20, 98, 64, 104], 0, "floor"],
        ["Hangar Row", [14, 54, 20, 104], 0, "floor"],
        ["A Choke", [14, 50, 20, 54], 0, "floor"],
        ["Terminal Road", [80, 98, 114, 104], 0, "floor"],
        ["East Service Road", [108, 44, 114, 104], 0, "floor"],
        ["B Choke", [108, 38, 114, 44], 0, "floor"],
        ["Fuel Lane", [74, 86, 80, 96], 0, "floor"],
        ["Fuel Bend", [66, 80, 80, 86], 0, "floor"],
        ["Fuel Gate", [66, 58, 72, 80], 0, "floor"],
    ],
    "ramps": [],
    "cover": [
        [8, 20, 10, 22, 200], [10, 20, 12, 22, 100], [20, 30, 22, 32, 160], [6, 40, 8, 42, 100],
        [24, 18, 26, 20, 100],
        [104, 18, 106, 20, 200], [106, 18, 108, 20, 100], [116, 28, 118, 30, 160], [122, 18, 124, 20, 100],
        [112, 34, 114, 36, 100],
        [44, 48, 46, 50, 200], [46, 48, 48, 50, 100], [58, 52, 60, 54, 200], [70, 46, 72, 48, 200],
        [72, 46, 74, 48, 100], [84, 52, 86, 54, 200], [38, 54, 40, 56, 100], [90, 48, 92, 50, 100],
        [16, 76, 18, 78, 100], [110, 70, 112, 72, 100], [36, 100, 38, 102, 100], [88, 100, 90, 102, 100],
    ],
    "routes": [
        ["def_to_A", "def", [[52, 9], [13, 15]], [5, 9]],
        ["def_to_B", "def", [[52, 9], [105, 15]], [5, 9]],
        ["atk_to_A_main", "atk", [[72, 101], [17, 101], [17, 51]], [11, 16]],
        ["atk_to_B_main", "atk", [[72, 101], [111, 101], [111, 39]], [11, 16]],
        ["atk_to_mid", "atk", [[72, 101], [69, 51]], [5, 9]],
        ["def_rotate_A_B", "def", [[13, 22], [52, 9], [105, 22]], [10, 18]],
        ["atk_rotate_A_B", "atk", [[17, 51], [33, 55], [66, 51], [111, 41]], [14, 26]],
    ],
}
