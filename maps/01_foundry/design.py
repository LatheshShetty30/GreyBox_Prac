# 01 Foundry v4: original design. Units: metres. u -> right, v -> down.
# Structure: DIAGONAL spawns (attackers south-west, defenders north-east). A sits on the north
# edge, B on the east edge, so both teams approach each site from a different side and the
# central Smelter is the only short link between the two halves.
MAP = {
    "id": "01_foundry",
    "name": "Foundry",
    "version": 4,
    "route_mode": "shortest",
    "theme": "Steelworks: smelter yard, gantries, kiln floor, slag walk",
    "identity": "Diagonal map: spawns in opposite corners, A on the north wall, B on the east wall. "
                "B is a raised kiln floor (+1.5 m) reached by three ramps; the Smelter in the "
                "middle links everything and is walled off from both spawns.",
    "areas": [
        ["Defender Spawn", [88, 4, 106, 16], 0, "spawn_def"],
        ["Attacker Spawn", [4, 84, 20, 98], 0, "spawn_atk"],
        # defender half
        ["Gantry", [56, 6, 88, 12], 0, "floor"],
        ["Rails", [96, 16, 104, 44], 0, "floor"],
        ["Crane", [62, 12, 66, 40], 0, "floor"],
        # A (north)
        ["A Site", [30, 6, 56, 28], 0, "site"],
        ["Furnace", [42, 28, 46, 40], 0, "floor"],
        ["Yard", [8, 14, 26, 30], 0, "floor"],
        ["A Door", [26, 19, 30, 23], 0, "floor"],
        ["Slag", [8, 30, 12, 84], 0, "floor"],
        # mid
        ["Smelter", [38, 40, 66, 60], 0, "floor"],
        ["Ore", [36, 60, 40, 86], 0, "floor"],
        ["Ingots", [20, 86, 40, 92], 0, "floor"],
        ["Kiln", [66, 54, 80, 60], 0, "floor"],
        # B (east, raised)
        ["B Site", [80, 50, 104, 72], 1.5, "site"],
        ["Docks", [20, 92, 54, 98], 0, "floor"],
        ["Moulds", [54, 86, 58, 98], 0, "floor"],
        ["East Dock", [58, 86, 88, 92], 0, "floor"],
        ["B Main", [82, 78, 88, 86], 0, "floor"],
        ["Coal", [88, 76, 104, 86], 0, "floor"],
        # v4: raised positions inside both sites
        ["Ladle", [30, 6, 38, 12], 1.5, "floor"],
        ["Hopper", [98, 66, 104, 72], 3, "floor"],
    ],
    "ramps": [
        [[96, 44, 104, 50], 0, 1.5, "+v"],      # Rails up onto B
        [[72, 54, 80, 60], 0, 1.5, "+u"],       # Kiln up onto B
        [[82, 72, 88, 78], 0, 1.5, "-v"],       # B Main up onto B
        [[38, 6, 42, 12], 0, 1.5, "-u"],        # A floor up to the Ladle
        [[92, 66, 98, 72], 1.5, 3, "+u"],       # B floor up to the Hopper
    ],
    "plants": {
        "A Site": [[47, 17], [[31.5, 11], [44, 33], [27, 21]]],
        "B Site": [[90, 62], [[99, 71], [77, 57], [100, 47]]],
    },
    "cover": [
        [36, 12, 38, 14, 200], [38, 12, 40, 14, 100], [48, 20, 50, 22, 160], [52, 10, 54, 12, 100],
        [33, 24, 35, 26, 100],
        [86, 56, 88, 58, 200], [88, 56, 90, 58, 100], [96, 64, 98, 66, 160], [100, 54, 102, 56, 100],
        [84, 66, 86, 68, 160],
        [50, 46, 52, 48, 160], [56, 52, 58, 54, 100], [44, 56, 46, 58, 100],
        [20, 20, 22, 22, 160], [88, 80, 90, 82, 100], [64, 88, 66, 90, 100], [36, 74, 38, 76, 100],
    ],
    "routes": [
        ["def_to_A", "def", [[97, 10], [57, 9]], [5, 9]],
        ["def_to_B", "def", [[97, 10], [100, 51]], [5, 9]],
        ["atk_to_A_main", "atk", [[12, 91], [10, 30], [29, 21]], [11, 16]],
        ["atk_to_B_main", "atk", [[12, 91], [85, 89], [85, 73]], [11, 16]],
        ["atk_to_mid", "atk", [[12, 91], [44, 58]], [5, 9]],
        ["def_rotate_A_B", "def", [[43, 17], [97, 10], [92, 61]], [10, 18]],
        ["atk_rotate_A_B", "atk", [[31, 21], [10, 30], [12, 91], [85, 89], [85, 73]], [14, 26]],
    ],
}
