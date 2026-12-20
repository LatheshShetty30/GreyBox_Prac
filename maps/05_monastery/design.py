# 05 Monastery v4: original design. Units: metres. u -> right, v -> down.
# Structure: END-TO-END, CENTRED, but lopsided: A is high (+3 m) and far west, reached by a long
# switchback; B is lower (+1.5 m) on the east. The solid Chapter House stands between the spawns.
MAP = {
    "id": "05_monastery",
    "name": "Monastery",
    "version": 4,
    "route_mode": "shortest",
    "theme": "Mountain monastery: pilgrim road, switchbacks, cloister court, chapter house",
    "identity": "Every attack is uphill: attackers start at 0 m, B sits at +1.5 m, A at +3 m and the "
                "defenders at +4.5 m. The Chapter House blocks the centre; the Court below it is "
                "mid, with prayer steps up to A and a bell-tower stair to B. v3: the Cells runs from "
                "the top of the Prayer to a second door in A's east wall.",
    "areas": [
        ["Defender Spawn", [48, 4, 62, 14], 4.5, "spawn_def"],
        ["Attacker Spawn", [44, 106, 60, 116], 0, "spawn_atk"],
        # defender walks (+4.5 m)
        ["Parapet", [18, 8, 48, 12], 4.5, "floor"],
        ["Abbot", [62, 8, 92, 12], 4.5, "floor"],
        # A (west, +3 m)
        ["A Scriptorium", [4, 22, 28, 40], 3, "site"],
        ["Lectern", [4, 22, 10, 28], 4.5, "floor"],
        ["A Choke", [12, 40, 18, 44], 3, "floor"],
        ["Herbs", [6, 44, 36, 50], 3, "floor"],
        ["_prayer_top", [30, 50, 36, 56], 3, "floor"],
        # v3: second way into A, north from the top of the Prayer to a door in A's east wall
        ["Cells", [30, 26, 34, 50], 3, "floor"],
        ["_cell_door", [28, 26, 30, 32], 3, "floor"],
        ["Switchback", [16, 50, 20, 80], 1.5, "floor"],
        ["Pilgrim", [14, 108, 44, 114], 0, "floor"],
        ["_pilgrim_bend", [16, 80, 20, 108], 0, "floor"],
        # B (east, +1.5 m)
        ["B Refectory", [72, 32, 98, 52], 1.5, "site"],
        ["Pulpit", [92, 46, 98, 52], 3, "floor"],
        ["B Choke", [86, 52, 92, 56], 1.5, "floor"],
        ["Vineyard", [86, 56, 92, 80], 1.5, "floor"],
        ["_vine_low", [86, 80, 92, 108], 0, "floor"],
        ["Cloister", [60, 108, 92, 114], 0, "floor"],
        ["Tower", [66, 42, 72, 52], 1.5, "floor"],
        # mid
        ["Court", [36, 70, 72, 84], 0, "floor"],
        ["Gate", [50, 84, 54, 106], 0, "floor"],
        ["Crypt", [20, 74, 36, 80], 0, "floor"],
        ["Vault", [72, 74, 86, 80], 0, "floor"],
        ["Prayer", [30, 56, 36, 74], 0, "floor"],
        ["_tower_low", [66, 58, 72, 70], 0, "floor"],
    ],
    "ramps": [
        [[18, 12, 24, 22], 3, 4.5, "-v"],     # Bell Stair down into A
        [[86, 12, 92, 32], 1.5, 4.5, "-v"],   # Cellar Stair down into B
        [[16, 80, 20, 92], 0, 1.5, "-v"],     # Switchback lower flight
        [[16, 50, 20, 60], 1.5, 3, "-v"],     # Switchback upper flight
        [[86, 80, 92, 92], 0, 1.5, "-v"],     # Vineyard steps
        [[30, 56, 36, 74], 0, 3, "-v"],       # Prayer (court up to the herb garden)
        [[66, 52, 72, 58], 0, 1.5, "-v"],     # Tower stair (court up to B), v4: rises right at the door
        [[10, 22, 14, 28], 3, 4.5, "-u"],     # A up to the Lectern
        [[92, 40, 98, 46], 1.5, 3, "+v"],     # B up to the Pulpit
        [[20, 74, 36, 80], 0, 1.5, "-u"],     # Crypt: court up to the switchback
        [[72, 74, 86, 80], 0, 1.5, "+u"],     # Vault: court up to the vineyard
    ],
    "plants": {
        "A Scriptorium": [[19, 32], [[7, 25], [15, 42], [32, 30]]],
        "B Refectory": [[84, 42], [[95, 49], [89, 54], [69, 46]]],
    },
    "cover": [
        [14, 26, 16, 28, 200], [16, 26, 18, 28, 100], [20, 32, 22, 34, 160], [24, 24, 26, 26, 100],
        [76, 36, 78, 38, 200], [78, 36, 80, 38, 100], [90, 44, 92, 46, 160], [94, 36, 96, 38, 100],
        [80, 48, 82, 50, 160],
        [42, 74, 44, 76, 160], [58, 78, 60, 80, 100], [50, 72, 52, 74, 100],
        [20, 110, 22, 112, 100], [66, 110, 68, 112, 100], [26, 46, 28, 48, 100],
    ],
    "routes": [
        ["def_to_A", "def", [[55, 9], [21, 23]], [5, 9]],
        ["def_to_B", "def", [[55, 9], [89, 33]], [5, 9]],
        ["atk_to_A_main", "atk", [[52, 111], [18, 111], [15, 41]], [11, 16]],
        ["atk_to_B_main", "atk", [[52, 111], [89, 111], [89, 53]], [11, 16]],
        ["atk_to_mid", "atk", [[52, 111], [52, 76]], [5, 9]],
        ["def_rotate_A_B", "def", [[16, 30], [55, 9], [86, 42]], [10, 18]],
        ["atk_rotate_A_B", "atk", [[15, 41], [33, 62], [52, 77], [89, 77], [89, 53]], [14, 26]],
    ],
}
