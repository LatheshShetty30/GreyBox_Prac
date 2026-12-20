# 01 Foundry: original design. Units: metres. u -> right, v -> down. Defenders at the top.
# Parsed with ast.literal_eval by tools/greybox/mapgen.py (never executed).
MAP = {
    "id": "01_foundry",
    "name": "Foundry",
    "version": 1,
    "theme": "Steelworks: smelter yard, gantries, conveyor halls",
    "identity": "Classic three-lane 2-site map. B is a raised casting floor (+1.5 m) reached by ramps; "
                "the open Smelter Yard in mid feeds short side-entries into both sites.",
    # [callout, [u1, v1, u2, v2], height_m, kind]   kind: floor | site | spawn_atk | spawn_def
    "areas": [
        ["Defender Spawn", [46, 4, 66, 16], 0, "spawn_def"],
        ["Attacker Spawn", [46, 88, 66, 100], 0, "spawn_atk"],
        # --- A side (ground level)
        ["A Site", [8, 20, 34, 42], 0, "site"],
        ["A Office", [8, 12, 24, 20], 0, "floor"],
        ["Gantry West", [22, 8, 46, 14], 0, "floor"],
        ["A Chute", [13, 42, 19, 66], 0, "floor"],
        ["Slag Pit", [8, 64, 30, 78], 0, "floor"],
        ["Ingot Row", [22, 77, 30, 92], 0, "floor"],
        ["West Dock", [29, 86, 46, 92], 0, "floor"],
        ["A Furnace", [34, 39, 45, 44], 0, "floor"],
        # --- mid
        ["Smelter Yard", [44, 40, 68, 60], 0, "floor"],
        ["Ore Lane", [51, 60, 61, 88], 0, "floor"],
        ["Crane Hall", [52, 16, 60, 40], 0, "floor"],
        ["Flue", [29, 68, 52, 72], 0, "floor"],
        ["Pipes", [60, 66, 83, 71], 0, "floor"],
        # --- B side (casting floor raised to +1.5 m)
        ["B Kiln", [67, 39, 71, 44], 0, "floor"],
        ["B Kiln", [77, 39, 78, 44], 1.5, "floor"],
        ["B Site", [78, 20, 104, 42], 1.5, "site"],
        ["B Conveyor", [92, 52, 98, 66], 0, "floor"],
        ["B Conveyor", [92, 42, 98, 44], 1.5, "floor"],
        ["B Loft", [88, 8, 104, 20], 1.5, "floor"],
        ["Gantry East", [66, 8, 82, 14], 0, "floor"],
        ["Coal Store", [82, 64, 104, 78], 0, "floor"],
        ["Mould Row", [82, 77, 90, 92], 0, "floor"],
        ["East Dock", [66, 86, 83, 92], 0, "floor"],
    ],
    # [[u1, v1, u2, v2], z_start_m, z_end_m, direction]   z goes from start to end along direction
    "ramps": [
        [[71, 39, 77, 44], 0, 1.5, "+u"],
        [[92, 44, 98, 52], 0, 1.5, "-v"],
        [[82, 8, 88, 14], 0, 1.5, "+u"],
    ],
    # [u1, v1, u2, v2, height_cm]
    "cover": [
        [17, 27, 19, 29, 100], [19, 27, 21, 29, 200], [26, 34, 28, 36, 160], [11, 36, 13, 38, 100],
        [29, 24, 31, 26, 200],
        [85, 27, 87, 29, 200], [87, 27, 89, 29, 100], [96, 33, 98, 35, 160], [81, 24, 83, 26, 100],
        [99, 24, 101, 26, 200],
        [54, 48, 56, 52, 160], [47, 43, 49, 45, 100], [63, 55, 65, 57, 100], [59, 42, 61, 44, 200],
        [12, 70, 14, 72, 160], [23, 66, 25, 68, 100],
        [98, 70, 100, 72, 160], [86, 66, 88, 68, 100],
        [55, 76, 57, 78, 100],
    ],
    # [id, team, [[u, v], ...], [min_s, max_s]]
    "routes": [
        ["def_to_A", "def", [[56, 10], [46, 11], [23, 12.5], [16, 17], [16, 24]], [5, 9]],
        ["def_to_B", "def", [[56, 10], [66, 11], [81, 11], [88, 11], [96, 16], [96, 24]], [5, 9]],
        ["atk_to_A_main", "atk", [[56, 94], [47, 89], [26, 89], [26, 72], [16, 68], [16, 42]], [11, 16]],
        ["atk_to_B_main", "atk", [[56, 94], [65, 89], [86, 89], [86, 72], [95, 66], [95, 42]], [11, 16]],
        ["atk_to_mid", "atk", [[56, 94], [53, 80], [53, 62], [51, 51]], [5, 9]],
        ["def_rotate_A_B", "def", [[18, 33], [33, 41.5], [79, 41.5], [91, 31]], [10, 18]],
        ["atk_rotate_A_B", "atk", [[16, 55], [16, 66], [29, 70], [58, 69.5], [84, 69.5], [90, 70],
                                   [95, 64], [95, 55]], [14, 26]],
    ],
}
