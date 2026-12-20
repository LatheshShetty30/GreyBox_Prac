# 11 Canal v4: original design. Units: metres. u -> right, v -> down.
# Structure: DIAGONAL, 3 sites. The canal (solid) runs from the north-east corner to the
# south-west corner and splits the map: all three sites are on the defenders' (north-west)
# bank, and attackers must cross one of three bridges. B is in the middle of the bank, a full
# walk from the defender spawn (v1: 1.6 s).
MAP = {
    "id": "11_canal",
    "name": "Canal",
    "version": 4,
    "route_mode": "shortest",
    "theme": "Canal district: quays, lock gate, grand bridge, fish steps, basin walk",
    "identity": "Diagonal 3-site map. The canal splits the map corner to corner; the defenders hold the whole"
                " north-west bank with A, B and C spread along it. Attackers cross at the Keeper "
                "(A), the Grand Bridge (B) or the raised Fish Bridge ramp (C, +1.5 m). v3: a second crossing "
                "for A (Lift Bridge) and B (Sluice Bridge), so no site has a single bridge.",
    "areas": [
        ["Defender Spawn", [4, 4, 18, 16], 0, "spawn_def"],
        ["Attacker Spawn", [104, 86, 120, 98], 0, "spawn_atk"],
        # defender bank
        ["Quay", [18, 8, 70, 12], 0, "floor"],
        ["Towpath", [8, 16, 12, 64], 0, "floor"],
        ["Lock", [18, 12, 24, 30], 0, "floor"],
        ["Lockside", [24, 24, 44, 30], 0, "floor"],
        ["_lock_drop", [40, 30, 46, 36], 0, "floor"],
        ["A Site", [70, 6, 94, 26], 0, "site"],
        ["Crane", [88, 6, 94, 12], 1.5, "floor"],
        ["B Site", [40, 36, 62, 56], 0, "site"],
        ["Barge", [40, 50, 46, 56], 1.5, "floor"],
        ["C Site", [6, 64, 28, 88], 1.5, "site"],
        ["Belfry", [6, 82, 12, 88], 3, "floor"],
        ["Bank", [56, 30, 76, 36], 0, "floor"],
        ["_canal_walk_a", [70, 26, 76, 30], 0, "floor"],
        ["Basin", [22, 56, 44, 64], 0, "floor"],
        # attacker bank
        ["Embankment", [112, 24, 116, 86], 0, "floor"],
        ["Keeper", [94, 18, 116, 24], 0, "floor"],
        ["Steps", [90, 86, 104, 92], 0, "floor"],
        ["Market Street", [86, 44, 90, 92], 0, "floor"],
        ["Warehouse", [90, 44, 112, 48], 0, "floor"],
        ["Promenade", [48, 62, 86, 68], 0, "floor"],
        ["_promenade_east", [90, 66, 112, 70], 0, "floor"],
        ["Grand Bridge", [50, 56, 56, 62], 0, "floor"],
        ["Esplanade", [36, 92, 104, 98], 0, "floor"],
        ["Fish Steps", [36, 80, 42, 92], 0, "floor"],
        ["Ropes", [42, 62, 48, 80], 0, "floor"],
        ["_rope_turn", [36, 74, 48, 80], 0, "floor"],
        ["Fish Bridge", [28, 80, 36, 86], 0, "floor"],
        # v3: a second crossing for A and for B, each 10 m+ from the first
        ["Lift Bridge", [78, 26, 84, 40], 0, "floor"],
        ["_lift_foot", [78, 40, 90, 44], 0, "floor"],
        ["Sluice Bridge", [64, 40, 68, 62], 0, "floor"],
        ["_sluice_door", [62, 40, 64, 46], 0, "floor"],
    ],
    "ramps": [
        [[28, 80, 36, 86], 0, 1.5, "-u"],     # Fish Bridge: ramp bridge up into C
        [[8, 56, 12, 64], 0, 1.5, "+v"],      # Towpath up into C
        [[82, 6, 88, 12], 0, 1.5, "+u"],      # A up to the Crane
        [[46, 50, 50, 56], 0, 1.5, "-u"],     # B up to the Barge
        [[12, 82, 16, 88], 1.5, 3, "-u"],     # C up to the Belfry
        [[22, 58, 28, 64], 0, 1.5, "+v"],     # Basin up into C
    ],
    "plants": {
        "A Site": [[82, 16], [[91, 9], [73, 28], [97, 20]]],
        "B Site": [[52, 45], [[43, 53], [43, 33], [66, 43]]],
        "C Site": [[17, 76], [[9, 85], [30, 85], [10, 60]]],
    },
    "cover": [
        [74, 10, 76, 12, 200], [76, 10, 78, 12, 100], [86, 18, 88, 20, 160], [90, 20, 92, 22, 100],
        [72, 22, 74, 24, 100],
        [44, 40, 46, 42, 200], [46, 40, 48, 42, 100], [56, 48, 58, 50, 160], [50, 52, 52, 54, 100],
        [10, 68, 12, 70, 200], [14, 66, 16, 68, 100], [22, 78, 24, 80, 160], [8, 82, 10, 84, 100],
        [58, 64, 60, 66, 160], [76, 64, 78, 66, 100], [112, 50, 114, 52, 100], [60, 94, 62, 96, 100],
        [34, 8, 36, 10, 100],
    ],
    "routes": [
        ["def_to_A", "def", [[11, 10], [71, 9]], [5, 10]],
        ["def_to_B", "def", [[11, 10], [43, 37]], [5, 10]],
        ["def_to_C", "def", [[11, 10], [9, 65]], [5, 10]],
        ["atk_to_A_main", "atk", [[112, 92], [113, 21], [95, 21]], [11, 16]],
        ["atk_to_B", "atk", [[112, 92], [87, 89], [87, 65], [53, 57]], [11, 16]],
        ["atk_to_C_main", "atk", [[112, 92], [39, 95], [39, 83], [29, 83]], [11, 16]],
        ["atk_to_mid", "atk", [[112, 92], [87, 70], [72, 65]], [5, 9]],
        ["def_rotate_A_C", "def", [[82, 16], [73, 30], [51, 46], [33, 60], [17, 76]], [10, 18]],
        ["atk_rotate_A_C", "atk", [[95, 21], [113, 30], [100, 47], [87, 60], [66, 65], [45, 74], [29, 83]], [14, 26]],
    ],
}
