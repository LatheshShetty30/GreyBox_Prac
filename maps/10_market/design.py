# 10 Market v4: original design. Units: metres. u -> right, v -> down.
# Structure: END-TO-END, OFFSET, and flipped: the ATTACKERS start at the top (north-east) and the
# defenders at the bottom (south-west). Dense alleys: every site has two alleys in, and the
# Bazaar in the middle connects to both sites through narrow 4 m passages.
MAP = {
    "id": "10_market",
    "name": "Market",
    "version": 4,
    "route_mode": "shortest",
    "theme": "Old-town bazaar: lantern street, spice steps, silk row, dye works, pottery lane",
    "identity": "The densest route network in the collection, with attackers in the north. Each "
                "site has an outer alley and a bazaar alley (4-6 m chokes); the Cat Lanes give "
                "attackers a north-side rotation, and the defenders own the pottery lanes in the south.",
    "areas": [
        ["Attacker Spawn", [58, 4, 72, 14], 0, "spawn_atk"],
        ["Defender Spawn", [26, 90, 40, 100], 0, "spawn_def"],
        # north (attacker half)
        ["Lanterns", [10, 6, 58, 12], 0, "floor"],
        ["Scribes", [10, 12, 14, 52], 0, "floor"],
        ["Silk", [72, 8, 94, 14], 0, "floor"],
        ["Turn", [90, 14, 96, 42], 1.5, "floor"],
        ["_silk_bend", [84, 36, 96, 42], 1.5, "floor"],
        ["Weavers", [84, 42, 88, 60], 1.5, "floor"],
        ["Spice", [60, 14, 66, 26], 0, "floor"],
        ["Landing", [50, 26, 66, 32], 0, "floor"],
        ["_spice_low", [50, 32, 54, 40], 0, "floor"],
        ["Cats", [14, 28, 44, 32], 0, "floor"],
        ["_cat_link", [44, 28, 50, 32], 0, "floor"],
        ["Strays", [66, 28, 90, 32], 0, "floor"],
        # sites
        ["A Site", [4, 52, 26, 74], 0, "site"],
        ["Awning", [4, 52, 10, 58], 1.5, "floor"],
        ["B Site", [64, 60, 88, 82], 0, "site"],
        ["Stall", [82, 76, 88, 82], 1.5, "floor"],
        # mid
        ["Bazaar", [36, 40, 58, 72], 0, "floor"],
        ["Ink", [26, 58, 36, 62], 0, "floor"],
        ["Dye", [58, 64, 64, 68], 0, "floor"],
        # south (defender half)
        ["Stalls", [8, 92, 26, 98], 0, "floor"],
        ["Well", [8, 74, 14, 92], 0, "floor"],
        ["Pottery", [40, 92, 76, 98], 0, "floor"],
        ["Kiln", [70, 82, 76, 92], 0, "floor"],
        ["Beads", [36, 72, 40, 90], 0, "floor"],
    ],
    "ramps": [
        # v4: the Silk Turn and the Weavers run along an upper street, 1.5 m up
        [[90, 14, 96, 20], 0, 1.5, "+v"],       # Silk up to the Turn
        [[82, 28, 90, 32], 0, 1.5, "+u"],       # Strays up to the Turn
        [[84, 52, 88, 60], 0, 1.5, "-v"],       # Weavers stairs down into B (vertical entrance)
        [[4, 58, 10, 62], 0, 1.5, "-v"],        # A up to the Awning
        [[82, 70, 88, 76], 0, 1.5, "+v"],       # B up to the Stall
    ],
    "plants": {
        "A Site": [[17, 63], [[7, 55], [12, 50], [30, 60]]],
        "B Site": [[76, 70], [[85, 79], [86, 58], [61, 66]]],
    },
    "cover": [
        [18, 56, 20, 58, 200], [20, 56, 22, 58, 100], [18, 64, 20, 66, 160], [22, 54, 24, 56, 100],
        [6, 70, 8, 72, 100],
        [68, 64, 70, 66, 200], [70, 64, 72, 66, 100], [80, 72, 82, 74, 160], [84, 62, 86, 64, 100],
        [66, 78, 68, 80, 100],
        [42, 46, 44, 48, 160], [52, 60, 54, 62, 100], [46, 66, 48, 68, 100],
        [24, 8, 26, 10, 100], [20, 29, 22, 31, 100], [76, 29, 78, 31, 100], [48, 94, 50, 96, 100],
    ],
    "routes": [
        ["def_to_A", "def", [[33, 95], [12, 75]], [5, 9]],
        ["def_to_B", "def", [[33, 95], [73, 83]], [5, 9]],
        ["atk_to_A_main", "atk", [[65, 9], [12, 9], [12, 51]], [11, 16]],
        ["atk_to_B_main", "atk", [[65, 9], [93, 11], [86, 59]], [11, 16]],
        ["atk_to_mid", "atk", [[65, 9], [47, 52]], [5, 9]],
        ["def_rotate_A_B", "def", [[11, 75], [33, 95], [73, 83]], [10, 18]],
        ["atk_rotate_A_B", "atk", [[12, 51], [12, 30], [60, 29], [86, 59]], [14, 26]],
    ],
}
