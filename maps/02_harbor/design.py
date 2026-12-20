# 02 Harbor v4: original design. Units: metres. u -> right, v -> down.
# Structure: END-TO-END, OFFSET. Attackers come in from the town on the west (centre-left),
# defenders hold the harbour master's office on the east (upper right). The harbour basin
# (solid) fills the middle, so every route bends around the water.
MAP = {
    "id": "02_harbor",
    "name": "Harbor",
    "version": 4,
    "route_mode": "shortest",
    "theme": "Fishing harbour: quays, fish market, pier, cold-store warehouse",
    "identity": "West-to-east map with offset spawns. The basin blocks the middle: attackers go round it by "
                "the north quay to the open A Pier or by the cannery to the enclosed B Warehouse. The Fish "
                "Market south of the basin is the only short cut, with a slipway up to A and a crate alley "
                "into B. The Hatch off the Scales gives B a second, northern front (v3).",
    "areas": [
        ["Attacker Spawn", [4, 40, 16, 56], 0, "spawn_atk"],
        ["Defender Spawn", [100, 14, 114, 28], 0, "spawn_def"],
        # north: attackers -> A Pier
        ["Ropes", [8, 8, 12, 40], 0, "floor"],
        ["Quay", [8, 2, 36, 8], 0, "floor"],
        ["Nets", [32, 6, 48, 12], 0, "floor"],
        ["A Pier", [48, 4, 70, 20], 1.5, "site"],
        ["Deck", [64, 4, 70, 10], 3, "floor"],
        ["Slipway", [56, 28, 62, 44], 0, "floor"],
        ["Office", [70, 8, 106, 14], 0, "floor"],
        # mid
        ["Bait", [16, 50, 32, 56], 0, "floor"],
        ["Fish Market", [32, 44, 66, 60], 0, "floor"],
        ["Scales", [66, 44, 90, 50], 0, "floor"],
        ["Gallery", [92, 28, 96, 50], 0, "floor"],
        ["_gallery_link", [92, 24, 100, 28], 0, "floor"],
        # south: attackers -> B Warehouse
        ["Wharf", [8, 56, 12, 76], 0, "floor"],
        ["Cannery", [8, 76, 44, 82], 0, "floor"],
        ["Boats", [40, 72, 76, 78], 0, "floor"],
        ["_cannery_jog", [40, 72, 46, 82], 0, "floor"],
        ["Crates", [62, 60, 66, 72], 0, "floor"],
        ["_crate_turn", [66, 66, 76, 72], 0, "floor"],
        ["B Warehouse", [76, 56, 100, 80], 0, "site"],
        ["Loft", [76, 74, 84, 80], 1.5, "floor"],
        ["Ice", [106, 28, 110, 62], 0, "floor"],
        ["_ice_door", [100, 58, 106, 62], 0, "floor"],
        ["Hatch", [86, 50, 90, 56], 0, "floor"],
    ],
    "ramps": [
        [[56, 20, 62, 28], 0, 1.5, "-v"],       # Slipway: up from the market onto the pier
        [[44, 6, 48, 12], 0, 1.5, "+u"],        # Nets up onto the pier
        [[70, 8, 74, 14], 0, 1.5, "-u"],        # Office up onto the pier
        [[60, 4, 64, 10], 1.5, 3, "+u"],        # pier up to the Deck
        [[84, 74, 88, 80], 0, 1.5, "-u"],       # warehouse floor up to the Loft
    ],
    "plants": {
        "A Pier": [[56, 13], [[68, 8], [59, 34], [38, 9]]],
        "B Warehouse": [[87, 66], [[79, 77], [88, 52], [103, 60]]],
    },
    "cover": [
        [52, 8, 54, 10, 200], [54, 8, 56, 10, 100], [62, 16, 64, 18, 160], [56, 6, 58, 8, 100],
        [50, 16, 52, 18, 100],
        [80, 60, 82, 62, 200], [82, 60, 84, 62, 100], [92, 70, 94, 72, 160], [96, 58, 98, 60, 100],
        [92, 76, 94, 78, 160],
        [40, 50, 42, 52, 160], [54, 54, 56, 56, 100], [38, 56, 40, 58, 100],
        [16, 78, 18, 80, 100], [14, 4, 16, 6, 100], [82, 46, 84, 48, 100],
    ],
    "routes": [
        ["def_to_A", "def", [[107, 21], [71, 11]], [5, 9]],
        ["def_to_B", "def", [[107, 21], [99, 59]], [5, 9]],
        ["atk_to_A_main", "atk", [[10, 48], [11, 5], [47, 9]], [11, 16]],
        ["atk_to_B_main", "atk", [[10, 48], [11, 79], [75, 75]], [11, 16]],
        ["atk_to_mid", "atk", [[10, 48], [49, 52]], [5, 9]],
        ["def_rotate_A_B", "def", [[59, 14], [107, 21], [88, 68]], [10, 18]],
        ["atk_rotate_A_B", "atk", [[49, 9], [11, 5], [10, 48], [11, 79], [75, 75]], [14, 26]],
    ],
}
