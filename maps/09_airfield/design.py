# 09 Airfield v4: original design. Units: metres. u -> right, v -> down.
# Structure: END-TO-END, OFFSET, long range. The spawns are 20 m apart sideways. The open apron runs east-west across the middle,
# but the solid Terminal (defender side) and Fuel Depot (attacker side) stand between it and the
# spawns, so the long sightlines are across the apron, never spawn to spawn (v1: 8,644 pairs).
MAP = {
    "id": "09_airfield",
    "name": "Airfield",
    "version": 4,
    "route_mode": "shortest",
    "theme": "Regional airfield: hangars, terminal, fuel depot, taxiways, apron",
    "identity": "Long-range map. A Hangar (west, lower) and B Hangar (east, higher) are reached by long outer"
                " roads; the wide Apron through the middle links both hangars through taxi doors set up the "
                "hangar sides, 12 m+ from the main chokes, with crates breaking its 60 m sightlines.",
    "areas": [
        ["Defender Spawn", [44, 4, 60, 14], 0, "spawn_def"],
        ["Attacker Spawn", [64, 96, 80, 106], 0, "spawn_atk"],
        # defender side
        ["Taxiway", [10, 6, 44, 10], 0, "floor"],
        ["A Rear", [10, 10, 16, 14], 0, "floor"],
        ["Tarmac", [60, 6, 118, 10], 0, "floor"],
        ["B Rear", [102, 10, 108, 14], 0, "floor"],
        ["Gate", [80, 10, 86, 44], 0, "floor"],
        # hangars
        ["A Hangar", [4, 14, 28, 50], 0, "site"],
        ["Office", [4, 42, 10, 50], 1.5, "floor"],
        ["B Hangar", [100, 14, 126, 38], 1.5, "site"],
        ["Catwalk", [120, 32, 126, 38], 3, "floor"],
        # apron (mid)
        ["Apron", [32, 44, 108, 58], 0, "floor"],
        # v3: the taxi doors moved up the hangar sides, so each hangar has two fronts 12 m+ apart
        ["A Lane", [32, 30, 36, 44], 0, "floor"],
        ["A Door", [28, 30, 32, 36], 0, "floor"],
        ["B Lane", [94, 34, 98, 44], 0, "floor"],
        ["_lane_top", [94, 22, 98, 28], 1.5, "floor"],
        ["B Door", [98, 22, 100, 28], 1.5, "floor"],
        ["Stands", [20, 52, 32, 58], 0, "floor"],
        # attacker side
        ["Cargo", [20, 98, 64, 104], 0, "floor"],
        ["Hangars", [16, 54, 20, 104], 0, "floor"],
        ["A Choke", [16, 50, 20, 54], 0, "floor"],
        ["Terminal", [80, 98, 114, 104], 0, "floor"],
        ["Service", [110, 44, 114, 104], 0, "floor"],
        ["B Choke", [110, 38, 114, 44], 0, "floor"],
        ["Fuel", [74, 86, 80, 96], 0, "floor"],
        ["Bowser", [66, 80, 80, 86], 0, "floor"],
        ["Depot", [66, 58, 72, 80], 0, "floor"],
    ],
    "ramps": [
        # v4: B Hangar stands on a 1.5 m plinth; every door climbs onto it
        [[94, 28, 98, 34], 0, 1.5, "-v"],       # B Lane up to the side door (vertical entrance)
        [[110, 38, 114, 44], 0, 1.5, "-v"],     # B Choke up into the hangar
        [[102, 10, 108, 14], 0, 1.5, "+v"],     # B Rear up from the tarmac
        [[120, 26, 126, 32], 1.5, 3, "+v"],     # B up to the Catwalk
        [[4, 36, 10, 42], 0, 1.5, "+v"],        # A up to the Office
    ],
    "plants": {
        "A Hangar": [[17, 32], [[7, 46], [30, 33], [18, 52]]],
        "B Hangar": [[113, 26], [[123, 35], [96, 25], [111, 41]]],
    },
    "cover": [
        [8, 20, 10, 22, 200], [10, 20, 12, 22, 100], [20, 30, 22, 32, 160], [6, 30, 8, 32, 100],
        [24, 18, 26, 20, 100],
        [104, 18, 106, 20, 200], [106, 18, 108, 20, 100], [116, 20, 118, 22, 160], [122, 18, 124, 20, 100],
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
