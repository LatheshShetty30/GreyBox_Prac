"""Shared helpers and constants for the offline greybox tools.

Used by validate_spec.py and preview_2d.py (plain Python, not UE).
build_greybox.py runs inside UE5 and is deliberately self-contained.
Keep the metric defaults here in sync with docs/design-rules.md.
"""
import json
import math
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
ACTIVE_MAP_FILE = Path(__file__).resolve().parent / "active_map.txt"

BLOCK_TYPES = {"floor", "platform", "ramp", "wall", "cover", "ceiling", "mechanic", "outline"}
WALKABLE_TYPES = {"floor", "platform", "ramp"}
BLOCKING_TYPES = {"wall", "cover", "mechanic"}
ZONE_KINDS = {"site", "plant", "post", "spawn_atk", "spawn_def", "area"}
TEAMS = {"atk", "def", "neutral"}
RISE_DIRS = {"+x", "-x", "+y", "-y"}

# Metric defaults (docs/design-rules.md)
DEFAULT_RUN_SPEED = 675.0      # cm/s
COVER_HEIGHTS = (100, 160, 200)
COVER_TOLERANCE = 10
MIN_WALL_HEIGHT = 400
MAX_RAMP_DEG = 35.0
GRID = 50

# Spawn safety (docs/design-rules.md §9), checked by analysis.py on every collection map
EYE_HEIGHT = 165               # cm above the floor, standing
STEP_MAX = 60                  # cm, height change between neighbouring 50 cm cells without a ramp
MIN_DEF_SPAWN_TO_SITE_S = 4.0  # shortest walk, spawn edge -> site edge
MIN_ATK_SPAWN_TO_SITE_S = 9.0

# Preview colours
TYPE_COLORS = {
    "floor": "#c9c9c9",
    "platform": "#9fb0c0",
    "ramp": "#9cc0a8",
    "wall": "#343a40",
    "cover": "#c8a165",
    "ceiling": "#4c566a",
    "mechanic": "#f08c00",
    "outline": "#000000",
}
ZONE_COLORS = {
    "site": "#e03131",
    "plant": "#c2255c",
    "spawn_atk": "#d9480f",
    "spawn_def": "#1971c2",
    "area": "#5c5f66",
}
TEAM_COLORS = {"atk": "#d9480f", "def": "#1971c2", "neutral": "#495057"}


def resolve_spec_path(arg=None):
    """Spec path from CLI arg, else from active_map.txt (relative to repo root)."""
    if arg:
        return Path(arg).resolve()
    rel = ACTIVE_MAP_FILE.read_text(encoding="utf-8").strip()
    return (REPO_ROOT / rel).resolve()


def load_spec(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def run_speed(spec):
    return float(spec.get("run_speed", DEFAULT_RUN_SPEED))


def point3(p):
    return (float(p[0]), float(p[1]), float(p[2]) if len(p) > 2 else 0.0)


def route_length(points):
    pts = [point3(p) for p in points]
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))


def ramp_run_and_rise(block):
    """(horizontal run, vertical rise) of a ramp block."""
    x1, y1, x2, y2 = block["rect"]
    z0, z1 = block["z"]
    axis = block.get("rise", "+x")[1]
    run = (x2 - x1) if axis == "x" else (y2 - y1)
    return run, z1 - z0


def ramp_angle_deg(block):
    run, rise = ramp_run_and_rise(block)
    return math.degrees(math.atan2(rise, run)) if run > 0 else 90.0
ENTRANCE_GROUP_M = 10.0           # openings closer than this (walking outside sites) are one entrance
ATTACK_ENTRANCE_MAX_LEAD_S = 8.0  # an entrance attackers reach > 8 s after defenders is the defenders' own (calibrated on v2: attack entrances <= 5.7 s, defender doors >= 10 s)
MIN_ATTACK_ENTRANCES = 2          # every site needs at least this many attacker entrances
ATTACK_ENTRANCE_MAX_S = 18.0      # an entrance further than this from the attacker spawn does not count
# design-rules §11 (v4, after the Valorant comparison)
VERTICAL_ENTRANCE_LOOKBACK_M = 8.0  # an entrance is vertical if the last 8 m into it climb or drop
VERTICAL_ENTRANCE_DZ = 100.0        # ... by at least 1 m
LEVEL_MIN_DZ = 100.0                # floor heights this far apart are different levels
MIN_LEVELS = 2
RAISED_BAND_M = 6.0                 # a raised position may stand up to 6 m outside the site
NARROW_M = 4.0                      # corridor floor this wide or less is "narrow"
OPEN_M = 10.0                       # ... this wide or more is "open"
MIN_NARROW_SHARE = 0.15
MIN_OPEN_SHARE = 0.15
MIN_ONE_WORD_SHARE = 0.5
MIN_POST_PLANT = 2
POST_PLANT_SPREAD_M = 8.0
