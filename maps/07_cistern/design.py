# 07 Cistern v4: original design. Units: metres. u -> right, v -> down.
# Structure: END-TO-END, OFFSET, compact. Attackers enter at the bottom-left inlet, defenders
# hold the valve hall top-right. The Tank in the middle feeds TWO parallel tunnels into
# each site; the attackers' main routes go round the outside through the overflows.
MAP = {
    "id": "07_cistern",
    "name": "Cistern",
    "version": 4,
    "route_mode": "shortest",
    "theme": "Underground waterworks: valve hall, settling tank, culverts, sluices, overflows",
    "identity": "Compact tunnel map (4-6 m passages). The shared Tank opens into each site through a"
                " pair of tunnels (culverts to A, sluices to B). A pair a few metres apart is one front, so "
                "each site also has a way in from the outer galleries (A Choke, B Choke). Spawns are offset, "
                "not facing.",
    "areas": [
        ["Defender Spawn", [52, 4, 66, 14], 0, "spawn_def"],
        ["Attacker Spawn", [24, 92, 38, 102], 0, "spawn_atk"],
        # defender side
        ["Valves", [8, 6, 52, 10], 0, "floor"],
        ["Pumps", [8, 10, 26, 20], 0, "floor"],
        ["Filters", [66, 8, 80, 12], 0, "floor"],
        ["Shaft", [76, 12, 80, 34], 0, "floor"],
        ["Drain", [52, 14, 56, 30], 0, "floor"],
        # sites
        ["A Site", [4, 20, 26, 40], 0, "site"],
        ["Weir", [4, 28, 8, 36], 1.5, "floor"],
        ["B Site", [64, 34, 88, 54], 0, "site"],
        ["Ledge", [82, 34, 88, 40], 1.5, "floor"],
        # tank + parallel entries
        ["Tank", [34, 30, 58, 58], 0, "floor"],
        ["Culvert High", [26, 30, 34, 34], 0, "floor"],
        ["Culvert Low", [26, 36, 34, 40], 0, "floor"],
        ["Sluice North", [58, 38, 64, 42], 0, "floor"],
        ["Sluice South", [58, 45, 64, 49], 0, "floor"],
        # attacker side
        ["Inlet", [24, 70, 30, 92], 0, "floor"],
        ["Bend", [24, 64, 40, 70], 0, "floor"],
        ["_inlet_top", [36, 58, 40, 64], 0, "floor"],
        ["Overflow West", [10, 64, 24, 70], 0, "floor"],
        ["Gallery", [4, 46, 10, 100], 0, "floor"],
        ["_gallery_foot", [10, 94, 24, 100], 0, "floor"],
        ["A Choke", [10, 40, 16, 46], 0, "floor"],   # v3: moved west, 10 m+ from the culverts
        ["Grate", [4, 46, 16, 52], 0, "floor"],
        ["Overflow East", [40, 64, 84, 70], 1.5, "floor"],
        ["Rise", [78, 56, 84, 64], 0, "floor"],
        ["B Choke", [78, 54, 84, 56], 0, "floor"],
    ],
    "ramps": [
        [[40, 64, 46, 70], 0, 1.5, "+u"],       # Bend up into the raised overflow channel
        [[78, 56, 84, 64], 0, 1.5, "+v"],       # the Rise: channel down into the B Choke (v4 vertical entrance)
        [[8, 30, 12, 34], 0, 1.5, "-u"],        # A up to the Weir
        [[82, 40, 88, 44], 0, 1.5, "-v"],       # B up to the Ledge
    ],
    "plants": {
        "A Site": [[17, 30], [[6, 32], [30, 32], [13, 43]]],
        "B Site": [[75, 45], [[85, 37], [61, 40], [81, 55]]],
    },
    "cover": [
        [10, 22, 12, 24, 200], [12, 22, 14, 24, 100], [18, 32, 20, 34, 160], [22, 22, 24, 24, 100],
        [68, 38, 70, 40, 200], [70, 38, 72, 40, 100], [80, 46, 82, 48, 160], [66, 50, 68, 52, 100],
        [40, 36, 42, 38, 160], [50, 50, 52, 52, 100], [44, 46, 46, 48, 100],
        [52, 66, 54, 68, 100], [6, 70, 8, 72, 100],
    ],
    "routes": [
        ["def_to_A", "def", [[59, 9], [17, 21]], [5, 9]],
        ["def_to_B", "def", [[59, 9], [72, 35]], [5, 9]],
        ["atk_to_A_main", "atk", [[31, 97], [7, 60], [13, 41]], [10, 15]],
        ["atk_to_B_main", "atk", [[31, 97], [60, 67], [81, 55]], [10, 15]],
        ["atk_to_mid", "atk", [[31, 97], [46, 44]], [5, 9]],
        ["def_rotate_A_B", "def", [[15, 30], [59, 9], [76, 44]], [8, 16]],
        ["atk_rotate_A_B", "atk", [[13, 42], [7, 67], [32, 67], [81, 55]], [12, 24]],
    ],
}
