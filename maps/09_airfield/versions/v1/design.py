# 09 Airfield: original design. Units: metres. u -> right, v -> down. Defenders at the top.
MAP = {
    "id": "09_airfield",
    "name": "Airfield",
    "version": 1,
    "theme": "Regional airfield: hangars, runway apron, cargo sheds",
    "identity": "Large, open long-range map. Both sites are big hangars; mid is a wide Runway apron with "
                "scattered crates that break the long sightlines. Short apron doors link mid to each hangar.",
    "areas": [
        ["Defender Spawn", [56, 4, 72, 14], 0, "spawn_def"],
        ["Attacker Spawn", [56, 94, 72, 106], 0, "spawn_atk"],
        # defender side
        ["Apron North", [24, 6, 56, 12], 0, "floor"],
        ["A Office", [8, 6, 24, 22], 0, "floor"],
        ["Fuel Depot", [72, 6, 104, 12], 0, "floor"],
        ["B Office", [104, 6, 120, 22], 0, "floor"],
        ["Taxiway North", [60, 14, 68, 50], 0, "floor"],
        # sites
        ["A Hangar", [6, 22, 38, 50], 0, "site"],
        ["B Hangar", [90, 22, 122, 50], 0, "site"],
        ["A Apron Door", [38, 44, 44, 56], 0, "floor"],
        ["B Apron Door", [84, 44, 90, 56], 0, "floor"],
        # mid
        ["Runway", [44, 50, 84, 74], 0, "floor"],
        ["Taxiway South", [60, 74, 68, 94], 0, "floor"],
        # attacker side
        ["A Hangar Door", [14, 50, 22, 72], 0, "floor"],
        ["Cargo West", [6, 72, 40, 86], 0, "floor"],
        ["Terminal West", [36, 86, 56, 98], 0, "floor"],
        ["Hangar Row West", [40, 74, 46, 78], 0, "floor"],
        ["B Hangar Door", [106, 50, 114, 72], 0, "floor"],
        ["Cargo East", [88, 72, 122, 86], 0, "floor"],
        ["Terminal East", [72, 86, 92, 98], 0, "floor"],
        ["Hangar Row East", [82, 74, 88, 78], 0, "floor"],
    ],
    "ramps": [],
    "cover": [
        [12, 28, 14, 30, 200], [14, 28, 16, 30, 100], [26, 34, 28, 36, 160], [10, 42, 12, 44, 100],
        [32, 26, 34, 28, 200], [20, 44, 22, 46, 160], [30, 40, 32, 42, 100],
        [114, 28, 116, 30, 200], [112, 28, 114, 30, 100], [100, 34, 102, 36, 160], [116, 42, 118, 44, 100],
        [94, 26, 96, 28, 200], [106, 44, 108, 46, 160], [96, 40, 98, 42, 100],
        [52, 56, 54, 58, 200], [54, 56, 56, 58, 100], [74, 66, 76, 68, 200], [72, 66, 74, 68, 100],
        [63, 60, 65, 64, 160], [48, 68, 50, 70, 100], [78, 54, 80, 56, 100],
        [16, 76, 18, 78, 160], [110, 76, 112, 78, 160], [28, 80, 30, 82, 100], [98, 80, 100, 82, 100],
    ],
    "routes": [
        ["def_to_A", "def", [[64, 9], [24, 9], [16, 14], [16, 24]], [5, 9]],
        ["def_to_B", "def", [[64, 9], [104, 9], [112, 14], [112, 24]], [5, 9]],
        ["atk_to_A_main", "atk", [[64, 100], [52, 96], [38, 92], [37, 86], [30, 84], [18, 74], [18, 50]], [11, 16]],
        ["atk_to_B_main", "atk", [[64, 100], [76, 96], [90, 92], [91, 86], [98, 84], [110, 74], [110, 50]], [11, 16]],
        ["atk_to_mid", "atk", [[64, 100], [64, 74], [64, 66]], [5, 9]],
        ["def_rotate_A_B", "def", [[26, 46], [39, 48], [41, 52], [46, 53], [82, 53], [87, 52], [89, 48], [102, 46]], [10, 18]],
        ["atk_rotate_A_B", "atk", [[18, 60], [18, 73], [42, 76], [45, 75], [45, 72], [83, 72], [83, 75], [86, 76], [110, 73], [110, 60]], [14, 26]],
    ],
}
