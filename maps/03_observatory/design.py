# 03 Observatory v4: original design. Units: metres. u -> right, v -> down.
# Structure: END-TO-END, CENTRED, 3 sites. The solid dome sits directly in front of the defender
# spawn, so defenders must go round it to reach B (v1 put B 0.7 s from spawn). The defender
# half is a +3 m terrace; attackers climb into B and down-ramps lead defenders to A and C.
MAP = {
    "id": "03_observatory",
    "name": "Observatory",
    "version": 4,
    "route_mode": "shortest",
    "theme": "Hilltop observatory: dome, terraces, archive, lens rooms, planetarium",
    "identity": "3-site map. The dome blocks the centre: B is on a +3 m terrace south of it, reached by "
                "defenders round the ring and by attackers up two side halls; B's south wall faces the "
                "Planetarium (mid) with no way through. A (archive) and C (library) are low sites on the "
                "flanks, each with a long attacker walk and a cross-hall to the ring. v3: the Stars "
                "and Optics give A and C a second attacker way in, through the telescope halls.",
    "areas": [
        ["Defender Spawn", [54, 4, 70, 14], 3, "spawn_def"],
        ["Attacker Spawn", [54, 96, 70, 106], 0, "spawn_atk"],
        # defender terrace (+3 m)
        ["West Terrace", [14, 8, 54, 14], 3, "floor"],
        ["East Terrace", [70, 8, 110, 14], 3, "floor"],
        ["Crescent", [44, 14, 48, 44], 3, "floor"],
        ["Halo", [76, 14, 80, 44], 3, "floor"],
        ["B Site", [44, 42, 80, 58], 3, "site"],
        ["Dome", [58, 54, 66, 58], 4.5, "floor"],
        # A (west, low)
        ["A Site", [6, 24, 30, 40], 0, "site"],
        ["Telescope", [30, 30, 42, 36], 0, "floor"],
        ["A Choke", [14, 40, 20, 46], 0, "floor"],
        ["Garden", [8, 46, 30, 58], 0, "floor"],
        ["Colonnade", [26, 50, 30, 102], 0, "floor"],
        ["Refractor", [30, 50, 44, 56], 0, "floor"],
        ["West Cloister", [30, 96, 54, 102], 0, "floor"],
        # C (east, low)
        ["Library", [100, 22, 118, 26], 0, "floor"],
        ["C Site", [96, 26, 120, 50], 0, "site"],
        ["Balcony", [114, 42, 120, 50], 1.5, "floor"],
        ["Lenses", [82, 30, 96, 36], 0, "floor"],
        ["Gate", [100, 50, 104, 52], 0, "floor"],
        ["Portico", [100, 52, 104, 102], 0, "floor"],
        ["Prism", [80, 52, 100, 58], 0, "floor"],
        ["East Cloister", [70, 96, 100, 102], 0, "floor"],
        # mid
        ["Planetarium", [44, 64, 80, 76], 0, "floor"],
        ["West Arcade", [30, 68, 44, 74], 0, "floor"],
        ["East Arcade", [80, 68, 100, 74], 0, "floor"],
        ["Steps", [52, 76, 64, 80], 0, "floor"],
        ["_steps_low", [52, 80, 58, 96], 0, "floor"],
        # v3: second attacker entrances: A from the Refractor, C from the East Arcade
        ["Stars", [31, 36, 35, 50], 0, "floor"],
        ["Optics", [90, 36, 94, 68], 0, "floor"],
    ],
    "ramps": [
        [[14, 14, 20, 24], 0, 3, "-v"],     # Archive Stairs: terrace down into A
        [[104, 14, 110, 22], 0, 3, "-v"],   # Library Stairs: terrace down towards C
        [[36, 30, 44, 36], 0, 3, "+u"],     # Telescope up to the ring
        [[80, 30, 88, 36], 0, 3, "-u"],     # Lenses up to the ring
        [[36, 50, 44, 56], 0, 3, "+u"],     # Refractor up onto B
        [[80, 52, 88, 58], 0, 3, "-u"],     # Prism up onto B
        [[54, 54, 58, 58], 3, 4.5, "+u"],   # B up to the Dome
        [[114, 36, 120, 42], 0, 1.5, "+v"], # C up to the Balcony
    ],
    "plants": {
        "A Site": [[20, 32], [[17, 21], [33, 33], [9, 37]]],
        "B Site": [[62, 49], [[63, 56], [46, 40], [78, 40]]],
        "C Site": [[108, 37], [[117, 47], [103, 24], [94, 33]]],
    },
    "cover": [
        [10, 28, 12, 30, 200], [12, 28, 14, 30, 100], [22, 34, 24, 36, 160], [26, 26, 28, 28, 100],
        [100, 30, 102, 32, 200], [102, 30, 104, 32, 100], [112, 40, 114, 42, 160], [116, 30, 118, 32, 100],
        [108, 46, 110, 48, 100],
        [52, 46, 54, 48, 160], [66, 50, 68, 52, 200], [64, 50, 66, 52, 100], [72, 46, 74, 48, 160],
        [56, 68, 58, 70, 100], [68, 70, 70, 72, 160], [24, 52, 26, 54, 100], [102, 70, 104, 72, 100],
    ],
    "routes": [
        ["def_to_A", "def", [[62, 9], [17, 25]], [5, 10]],
        ["def_to_B", "def", [[62, 9], [46, 45]], [5, 10]],
        ["def_to_C", "def", [[62, 9], [106, 27]], [5, 10]],
        ["atk_to_A_main", "atk", [[62, 101], [17, 47]], [11, 16]],
        ["atk_to_B", "atk", [[62, 101], [43, 53]], [11, 16]],
        ["atk_to_C_main", "atk", [[62, 101], [102, 51]], [11, 16]],
        ["atk_to_mid", "atk", [[62, 101], [62, 66]], [5, 9]],
        ["def_rotate_A_C", "def", [[18, 35], [45, 33], [62, 50], [79, 33], [105, 42]], [10, 18]],
        ["atk_rotate_A_C", "atk", [[17, 48], [28, 99], [102, 99], [102, 51]], [14, 26]],
    ],
}
